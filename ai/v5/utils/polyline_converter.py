"""
개선된 Polyline 변환 유틸리티
Segmentation mask → Polyline 변환 시 안정성과 정확도 향상
"""
import numpy as np
import cv2
from typing import List, Tuple
from scipy import ndimage
from scipy.signal import savgol_filter
from sklearn.linear_model import RANSACRegressor, LinearRegression
from skimage import morphology


def improved_mask_to_polyline(mask,
                               class_id,
                               step_x=3,
                               min_area=50,
                               base_min_vertical_span=35,
                               roi_ratio=0.10,
                               poly_order=2,
                               max_dx_per_step=10,
                               sample_step_y=3,
                               use_morphology=True,
                               use_ransac=True,
                               use_savgol=True):
    """
    개선된 Segmentation mask → Polyline 변환

    개선사항:
    1. Morphological operations로 노이즈 제거
    2. RANSAC으로 outlier 제거 및 robust 피팅
    3. Savitzky-Golay 필터로 부드러운 곡선

    Args:
        mask: segmentation mask (H, W)
        class_id: 추출할 클래스 ID
        step_x: x축 샘플링 간격
        min_area: 최소 영역 크기
        base_min_vertical_span: 최소 세로 길이
        roi_ratio: 상단 제거 비율
        poly_order: 다항식 차수
        max_dx_per_step: 최대 x 변화량
        sample_step_y: y축 샘플링 간격
        use_morphology: Morphology 사용 여부
        use_ransac: RANSAC 사용 여부
        use_savgol: Savitzky-Golay 필터 사용 여부

    Returns:
        polylines: 추출된 polyline 리스트
    """
    h, w = mask.shape
    binary = (mask == class_id).astype(np.uint8)

    # 상단 일부 제거 (원근 수렴 영역에서 노이즈 감소)
    if roi_ratio > 0:
        cut_h = int(h * roi_ratio)
        binary[:cut_h, :] = 0

    if binary.sum() < min_area:
        return []

    # ========================================================================
    # 1. Morphological operations로 노이즈 제거 ⭐ 새로운 개선사항
    # ========================================================================
    if use_morphology:
        binary = apply_morphology_cleaning(binary, kernel_size=5)

    # Connected components
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    polylines = []

    for lab in range(1, num_labels):
        area = stats[lab, cv2.CC_STAT_AREA]
        x, y, bw, bh, _ = stats[lab]

        if area < min_area:
            continue

        # 컴포넌트의 위치에 따라 min_vertical_span 조정
        comp_center_y = y + bh / 2
        pos_factor = 0.7 + 0.3 * (comp_center_y / h)
        min_vertical_span = base_min_vertical_span * pos_factor

        if bh < min_vertical_span:
            continue

        # 벽/바닥 등 가로로 넓은 영역 제거
        if bw > bh * 3:
            continue

        comp_mask = (labels == lab).astype(np.uint8)

        # column-wise centerline 샘플
        xs = np.arange(x, x + bw, step_x)
        raw_pts = []

        for cx in xs:
            ys = np.where(comp_mask[:, cx] > 0)[0]
            if len(ys) == 0:
                continue
            cy = ys.mean()
            raw_pts.append([cx, cy])

        if len(raw_pts) < 5:
            continue

        raw_pts = np.array(raw_pts, dtype=np.float32)

        # y 기준 정렬
        raw_pts = raw_pts[np.argsort(raw_pts[:, 1])]

        # median filter로 y smoothing
        raw_pts[:, 1] = ndimage.median_filter(raw_pts[:, 1], size=7)

        # 세로 길이 체크
        if raw_pts[:, 1].max() - raw_pts[:, 1].min() < min_vertical_span:
            continue

        # ====================================================================
        # 2. RANSAC으로 outlier 제거 및 robust 피팅 ⭐ 새로운 개선사항
        # ====================================================================
        if use_ransac and len(raw_pts) >= 10:
            fitted_x, fitted_y = fit_with_ransac(raw_pts, poly_order=poly_order, sample_step_y=sample_step_y)
        else:
            # 기존 방식: 일반 다항식 피팅
            fitted_x, fitted_y = fit_polynomial(raw_pts, poly_order=poly_order, sample_step_y=sample_step_y)

        if fitted_x is None or len(fitted_x) < 5:
            continue

        # ====================================================================
        # 3. Savitzky-Golay 필터로 스무딩 ⭐ 새로운 개선사항
        # ====================================================================
        if use_savgol and len(fitted_x) >= 11:
            fitted_x = apply_savgol_filter(fitted_x, window_length=11, polyorder=min(3, poly_order))

        # 기울기 제한 (연속 점 사이 Δx 제한)
        fitted_x = np.array(fitted_x, dtype=np.float32)
        fitted_y = np.array(fitted_y, dtype=np.float32)

        for i in range(1, len(fitted_x)):
            dx = fitted_x[i] - fitted_x[i - 1]
            if abs(dx) > max_dx_per_step:
                fitted_x[i] = fitted_x[i - 1] + np.clip(dx, -max_dx_per_step, max_dx_per_step)

        # 이미지 범위로 클램프
        fitted_x = np.clip(fitted_x, 0, w - 1)
        fitted_y = np.clip(fitted_y, 0, h - 1)

        # 최종 polyline
        polyline = [(int(px), int(py)) for px, py in zip(fitted_x, fitted_y)]
        if len(polyline) >= 5:
            polylines.append(polyline)

    return polylines


def apply_morphology_cleaning(binary: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """
    Morphological operations로 노이즈 제거

    Args:
        binary: 이진 마스크
        kernel_size: 커널 크기

    Returns:
        cleaned: 정제된 마스크
    """
    # Closing: 작은 구멍 메우기
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_size, kernel_size))
    cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

    # Opening: 작은 노이즈 제거
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel)

    return cleaned


def fit_with_ransac(points: np.ndarray,
                    poly_order: int = 2,
                    sample_step_y: int = 3,
                    residual_threshold: float = 5.0) -> Tuple[np.ndarray, np.ndarray]:
    """
    RANSAC을 사용한 robust polynomial fitting

    Args:
        points: 포인트들 (N, 2) - (x, y)
        poly_order: 다항식 차수
        sample_step_y: y축 샘플링 간격
        residual_threshold: RANSAC residual 임계값

    Returns:
        fitted_x, fitted_y: 피팅된 좌표들
    """
    ys = points[:, 1].reshape(-1, 1)
    xs = points[:, 0]

    try:
        if poly_order == 1:
            # 직선: LinearRegression with RANSAC
            ransac = RANSACRegressor(
                estimator=LinearRegression(),
                residual_threshold=residual_threshold,
                random_state=42
            )
            ransac.fit(ys, xs)

            # Inliers만 사용하여 최종 피팅
            inlier_mask = ransac.inlier_mask_
            ys_inliers = ys[inlier_mask]
            xs_inliers = xs[inlier_mask]

            # 직선 피팅
            coeffs = np.polyfit(ys_inliers.ravel(), xs_inliers, deg=1)

        else:
            # 곡선: 다항식 피팅 후 RANSAC으로 outlier 제거
            # (sklearn의 RANSAC은 다항식을 직접 지원 안함, 수동 구현)
            coeffs_init = np.polyfit(ys.ravel(), xs, deg=poly_order)
            poly_init = np.poly1d(coeffs_init)
            predicted_x = poly_init(ys.ravel())

            # Residual 계산
            residuals = np.abs(xs - predicted_x)
            inlier_mask = residuals < residual_threshold

            # Inliers만 사용하여 재피팅
            if inlier_mask.sum() >= 5:
                ys_inliers = ys[inlier_mask].ravel()
                xs_inliers = xs[inlier_mask]
                coeffs = np.polyfit(ys_inliers, xs_inliers, deg=poly_order)
            else:
                coeffs = coeffs_init

        # 피팅된 곡선 생성
        y_min, y_max = ys.min(), ys.max()
        fitted_y = np.arange(y_min, y_max + 1, sample_step_y)
        poly = np.poly1d(coeffs)
        fitted_x = poly(fitted_y)

        return fitted_x, fitted_y

    except Exception as e:
        # RANSAC 실패 시 일반 피팅으로 폴백
        return fit_polynomial(points, poly_order, sample_step_y)


def fit_polynomial(points: np.ndarray,
                   poly_order: int = 2,
                   sample_step_y: int = 3) -> Tuple[np.ndarray, np.ndarray]:
    """
    일반 다항식 피팅 (기존 방식)

    Args:
        points: 포인트들 (N, 2)
        poly_order: 다항식 차수
        sample_step_y: y축 샘플링 간격

    Returns:
        fitted_x, fitted_y: 피팅된 좌표들
    """
    ys = points[:, 1]
    xs = points[:, 0]

    deg = 1 if len(points) < 10 else poly_order

    try:
        coeffs = np.polyfit(ys, xs, deg=deg)
        y_min, y_max = ys.min(), ys.max()
        fitted_y = np.arange(y_min, y_max + 1, sample_step_y)
        poly = np.poly1d(coeffs)
        fitted_x = poly(fitted_y)
        return fitted_x, fitted_y
    except np.linalg.LinAlgError:
        return xs, ys


def apply_savgol_filter(data: np.ndarray,
                        window_length: int = 11,
                        polyorder: int = 3) -> np.ndarray:
    """
    Savitzky-Golay 필터로 데이터 스무딩

    Args:
        data: 입력 데이터 (1D)
        window_length: 윈도우 길이 (홀수)
        polyorder: 다항식 차수

    Returns:
        smoothed: 스무딩된 데이터
    """
    if len(data) < window_length:
        return data

    # window_length는 홀수여야 함
    if window_length % 2 == 0:
        window_length += 1

    # polyorder는 window_length보다 작아야 함
    polyorder = min(polyorder, window_length - 1)

    try:
        smoothed = savgol_filter(data, window_length=window_length, polyorder=polyorder)
        return smoothed
    except Exception:
        return data


# ============================================================================
# V5 호환 함수 (기존 코드와의 호환성 유지)
# ============================================================================
def mask_to_polyline_v5(mask,
                        class_id,
                        step_x=3,
                        min_area=50,
                        base_min_vertical_span=35,
                        roi_ratio=0.10,
                        poly_order=2,
                        max_dx_per_step=10,
                        sample_step_y=3):
    """
    V5 호환 함수 (개선 기능 적용)
    기본적으로 모든 개선사항을 활성화
    """
    return improved_mask_to_polyline(
        mask=mask,
        class_id=class_id,
        step_x=step_x,
        min_area=min_area,
        base_min_vertical_span=base_min_vertical_span,
        roi_ratio=roi_ratio,
        poly_order=poly_order,
        max_dx_per_step=max_dx_per_step,
        sample_step_y=sample_step_y,
        use_morphology=True,
        use_ransac=True,
        use_savgol=True
    )
