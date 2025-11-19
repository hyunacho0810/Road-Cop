"""
차선 안정화 유틸리티
고정 CCTV 환경에서 차선 검출을 안정화하는 모듈
"""
import numpy as np
import cv2
from typing import List, Dict, Optional, Tuple
from collections import deque
from scipy.signal import savgol_filter
from sklearn.linear_model import RANSACRegressor
from scipy.spatial.distance import cdist


class TemporalLaneStabilizer:
    """
    시간적 안정화 (Temporal Stabilization)
    여러 프레임의 차선 정보를 버퍼링하여 안정적인 차선 출력
    """

    def __init__(self,
                 fps: int = 15,
                 video_duration: Optional[float] = None,
                 buffer_seconds: Optional[float] = None,
                 confidence_threshold: float = 0.6):
        """
        Args:
            fps: 영상 FPS
            video_duration: 전체 영상 길이 (초). None이면 실시간 스트리밍으로 간주
            buffer_seconds: 버퍼 크기 (초). None이면 자동 계산
            confidence_threshold: 신뢰도 임계값 (버퍼에 추가할 최소 신뢰도)
        """
        self.fps = fps
        self.confidence_threshold = confidence_threshold

        # 적응적 버퍼 크기 계산
        if buffer_seconds is None:
            buffer_seconds = self._calculate_buffer_seconds(video_duration)

        self.buffer_size = int(fps * buffer_seconds)

        # 차선 버퍼: deque로 구현 (FIFO)
        self.lane_buffer = deque(maxlen=self.buffer_size)

        # 안정화된 차선 (캐시)
        self.stable_lanes: Optional[List[Dict]] = None

        # 통계
        self.total_frames = 0
        self.accepted_frames = 0

        print(f"✓ TemporalLaneStabilizer 초기화")
        print(f"  - FPS: {fps}")
        print(f"  - Buffer: {buffer_seconds:.1f}s ({self.buffer_size} frames)")
        print(f"  - Confidence threshold: {confidence_threshold}")

    def _calculate_buffer_seconds(self, video_duration: Optional[float]) -> float:
        """
        영상 길이에 따라 적응적으로 버퍼 크기 결정

        Args:
            video_duration: 영상 길이 (초), None이면 실시간

        Returns:
            buffer_seconds: 버퍼 크기 (초)
        """
        if video_duration is None:
            # 실시간 스트리밍: 짧은 버퍼 (낮은 지연)
            return 2.0
        elif video_duration < 15:
            # 15초 미만 짧은 영상: 2초 버퍼
            return 2.0
        elif video_duration < 60:
            # 1분 미만: 3초 버퍼
            return 3.0
        else:
            # 긴 영상: 5초 버퍼
            return 5.0

    def update(self, current_lanes: List[Dict], frame_confidence: float = 1.0) -> List[Dict]:
        """
        새로운 프레임의 차선 정보로 업데이트하고 안정화된 차선 반환

        Args:
            current_lanes: 현재 프레임에서 검출된 차선들
                [{'points': [(x,y), ...], 'lane_type': 'white_solid', ...}, ...]
            frame_confidence: 현재 검출의 신뢰도 (0~1)

        Returns:
            stabilized_lanes: 안정화된 차선들
        """
        self.total_frames += 1

        # 신뢰도 높은 프레임만 버퍼에 추가
        if frame_confidence >= self.confidence_threshold and len(current_lanes) > 0:
            self.lane_buffer.append({
                'lanes': current_lanes,
                'confidence': frame_confidence
            })
            self.accepted_frames += 1

        # 버퍼가 충분히 쌓였으면 안정화 수행
        min_buffer = min(10, self.buffer_size // 3)  # 최소 10 프레임 또는 버퍼의 1/3

        if len(self.lane_buffer) >= min_buffer:
            self.stable_lanes = self._compute_stable_lanes()
            return self.stable_lanes

        # 아직 안정화 안됐으면 현재 차선 또는 이전 안정 차선 반환
        if self.stable_lanes is not None:
            return self.stable_lanes
        else:
            return current_lanes

    def _compute_stable_lanes(self) -> List[Dict]:
        """
        버퍼에 쌓인 여러 프레임의 차선 좌표를 평균/중앙값으로 안정화

        Returns:
            stabilized_lanes: 안정화된 차선들
        """
        if len(self.lane_buffer) == 0:
            return []

        # 모든 프레임의 차선 수집
        all_frame_lanes = [frame_data['lanes'] for frame_data in self.lane_buffer]

        # 차선 매칭 및 클러스터링
        # (같은 차선을 프레임마다 추적하기 위해 spatial clustering 사용)
        stabilized = self._cluster_and_average_lanes(all_frame_lanes)

        return stabilized

    def _cluster_and_average_lanes(self, all_frame_lanes: List[List[Dict]]) -> List[Dict]:
        """
        여러 프레임의 차선들을 클러스터링하고 평균화

        Args:
            all_frame_lanes: 각 프레임의 차선 리스트들

        Returns:
            averaged_lanes: 평균화된 차선들
        """
        if len(all_frame_lanes) == 0:
            return []

        # 모든 차선을 평탄화 (프레임 인덱스 포함)
        all_lanes_flat = []
        for frame_idx, frame_lanes in enumerate(all_frame_lanes):
            for lane in frame_lanes:
                all_lanes_flat.append({
                    'frame_idx': frame_idx,
                    'lane': lane
                })

        if len(all_lanes_flat) == 0:
            return []

        # 차선 중심점 계산 (클러스터링 기준)
        lane_centers = []
        for item in all_lanes_flat:
            points = item['lane']['points']
            if len(points) > 0:
                center_x = np.mean([p[0] for p in points])
                center_y = np.mean([p[1] for p in points])
                lane_centers.append([center_x, center_y])
            else:
                lane_centers.append([0, 0])

        lane_centers = np.array(lane_centers)

        # 거리 기반 클러스터링 (간단한 방법: 가까운 차선끼리 그룹화)
        clusters = self._simple_clustering(lane_centers, all_lanes_flat, threshold=100)

        # 각 클러스터별로 차선 평균화
        averaged_lanes = []
        for cluster in clusters:
            if len(cluster) < 3:  # 너무 적은 샘플은 무시
                continue

            averaged_lane = self._average_lane_points(cluster)
            if averaged_lane is not None:
                averaged_lanes.append(averaged_lane)

        return averaged_lanes

    def _simple_clustering(self, centers: np.ndarray, lanes: List[Dict], threshold: float) -> List[List[Dict]]:
        """
        간단한 거리 기반 클러스터링

        Args:
            centers: 차선 중심점들 (N, 2)
            lanes: 차선 데이터들
            threshold: 클러스터링 거리 임계값

        Returns:
            clusters: 차선 클러스터들
        """
        n = len(centers)
        if n == 0:
            return []

        visited = [False] * n
        clusters = []

        for i in range(n):
            if visited[i]:
                continue

            # 새 클러스터 시작
            cluster = [lanes[i]]
            visited[i] = True

            # 가까운 차선들을 같은 클러스터에 추가
            for j in range(i + 1, n):
                if visited[j]:
                    continue

                dist = np.linalg.norm(centers[i] - centers[j])
                if dist < threshold:
                    cluster.append(lanes[j])
                    visited[j] = True

            clusters.append(cluster)

        return clusters

    def _average_lane_points(self, lane_cluster: List[Dict]) -> Optional[Dict]:
        """
        같은 클러스터의 차선들을 평균화

        Args:
            lane_cluster: 같은 차선으로 판단된 여러 프레임의 차선들

        Returns:
            averaged_lane: 평균화된 차선
        """
        if len(lane_cluster) == 0:
            return None

        # lane_type은 다수결로 결정
        lane_types = [item['lane']['lane_type'] for item in lane_cluster]
        most_common_type = max(set(lane_types), key=lane_types.count)

        # 모든 포인트 수집
        all_points = []
        for item in lane_cluster:
            all_points.extend(item['lane']['points'])

        if len(all_points) < 5:
            return None

        # Y 값을 기준으로 그룹화하여 X 값 평균 (차선은 세로 방향이므로)
        points_array = np.array(all_points)

        # Y 값을 구간별로 나누어 평균
        y_min, y_max = points_array[:, 1].min(), points_array[:, 1].max()
        num_bins = min(50, int(y_max - y_min) // 5)

        if num_bins < 5:
            return None

        y_bins = np.linspace(y_min, y_max, num_bins)
        averaged_points = []

        for i in range(len(y_bins) - 1):
            y_low, y_high = y_bins[i], y_bins[i + 1]
            mask = (points_array[:, 1] >= y_low) & (points_array[:, 1] < y_high)

            if mask.sum() > 0:
                x_median = np.median(points_array[mask, 0])
                y_median = np.median(points_array[mask, 1])
                averaged_points.append((x_median, y_median))

        if len(averaged_points) < 5:
            return None

        return {
            'points': averaged_points,
            'lane_type': most_common_type
        }

    def reset(self):
        """버퍼 초기화"""
        self.lane_buffer.clear()
        self.stable_lanes = None
        self.total_frames = 0
        self.accepted_frames = 0

    def get_stats(self) -> Dict:
        """통계 정보 반환"""
        acceptance_rate = self.accepted_frames / self.total_frames if self.total_frames > 0 else 0
        return {
            'total_frames': self.total_frames,
            'accepted_frames': self.accepted_frames,
            'acceptance_rate': acceptance_rate,
            'buffer_fill': len(self.lane_buffer) / self.buffer_size
        }


class FixedCameraLaneStabilizer:
    """
    고정 CCTV 기준 차선 안정화
    영상 초반에 기준 차선을 설정하고, 이후 검출이 불안정하면 기준 차선 사용
    """

    def __init__(self,
                 calibration_frames: int = 20,
                 deviation_threshold: float = 50.0,
                 min_lane_count: int = 2):
        """
        Args:
            calibration_frames: 캘리브레이션에 사용할 프레임 수
            deviation_threshold: 기준 차선과의 최대 허용 편차 (픽셀)
            min_lane_count: calibration에 사용할 최소 차선 개수 (차량 간섭 필터)
        """
        self.calibration_frames = calibration_frames
        self.deviation_threshold = deviation_threshold
        self.min_lane_count = min_lane_count

        # 캘리브레이션 데이터
        self.calibration_buffer = []
        self.reference_lanes: Optional[List[Dict]] = None
        self.is_calibrated = False

        # 통계
        self.frame_count = 0
        self.reference_used_count = 0

        print(f"✓ FixedCameraLaneStabilizer 초기화")
        print(f"  - Calibration frames: {calibration_frames}")
        print(f"  - Deviation threshold: {deviation_threshold}px")
        print(f"  - Min lane count: {min_lane_count} (차량 간섭 필터)")

    def update(self, current_lanes: List[Dict]) -> List[Dict]:
        """
        차선 업데이트 및 안정화

        Args:
            current_lanes: 현재 프레임의 차선들

        Returns:
            stabilized_lanes: 안정화된 차선들
        """
        self.frame_count += 1

        # 캘리브레이션 단계
        if not self.is_calibrated:
            # 차량 간섭 필터: 차선이 충분히 검출된 프레임만 사용
            if len(current_lanes) >= self.min_lane_count:
                self.calibration_buffer.append(current_lanes)

            if len(self.calibration_buffer) >= self.calibration_frames:
                self._calibrate()

            return current_lanes

        # 캘리브레이션 완료 후: 항상 기준 차선 사용 (고정 CCTV)
        self.reference_used_count += 1
        return self.reference_lanes if self.reference_lanes else current_lanes

    def _calibrate(self):
        """캘리브레이션 수행 (기준 차선 설정)"""
        print(f"🎯 고정 카메라 캘리브레이션 수행 ({len(self.calibration_buffer)} frames)")

        # 모든 프레임의 차선을 평균화
        self.reference_lanes = self._average_lanes(self.calibration_buffer)
        self.is_calibrated = True

        print(f"✓ 기준 차선 설정 완료: {len(self.reference_lanes)}개")

    def _average_lanes(self, all_frame_lanes: List[List[Dict]]) -> List[Dict]:
        """
        여러 프레임의 차선들을 평균화 (TemporalLaneStabilizer와 유사)
        """
        # 간단한 버전: 첫 프레임의 차선 개수를 기준으로
        if len(all_frame_lanes) == 0:
            return []

        # 가장 많이 나온 차선 개수 찾기
        lane_counts = [len(lanes) for lanes in all_frame_lanes]
        most_common_count = max(set(lane_counts), key=lane_counts.count)

        # 해당 개수의 차선을 가진 프레임들만 사용
        valid_frames = [lanes for lanes in all_frame_lanes if len(lanes) == most_common_count]

        if len(valid_frames) == 0:
            return all_frame_lanes[0] if len(all_frame_lanes) > 0 else []

        # 각 차선 인덱스별로 평균
        averaged_lanes = []
        for lane_idx in range(most_common_count):
            lane_points_list = []
            lane_types = []

            for frame_lanes in valid_frames:
                if lane_idx < len(frame_lanes):
                    lane_points_list.append(frame_lanes[lane_idx]['points'])
                    lane_types.append(frame_lanes[lane_idx]['lane_type'])

            # 포인트 평균
            if len(lane_points_list) > 0:
                averaged_points = self._average_points(lane_points_list)
                most_common_type = max(set(lane_types), key=lane_types.count)

                averaged_lanes.append({
                    'points': averaged_points,
                    'lane_type': most_common_type
                })

        return averaged_lanes

    def _average_points(self, points_list: List[List[Tuple[float, float]]]) -> List[Tuple[float, float]]:
        """
        여러 차선의 포인트들을 평균화
        """
        if len(points_list) == 0:
            return []

        # 모든 포인트 수집
        all_points = []
        for points in points_list:
            all_points.extend(points)

        all_points = np.array(all_points)

        # Y 값 기준으로 그룹화하여 X 평균
        y_min, y_max = all_points[:, 1].min(), all_points[:, 1].max()
        num_bins = min(50, int(y_max - y_min) // 5)

        if num_bins < 5:
            return [(p[0], p[1]) for p in all_points[::max(1, len(all_points) // 20)]]

        y_bins = np.linspace(y_min, y_max, num_bins)
        averaged_points = []

        for i in range(len(y_bins) - 1):
            y_low, y_high = y_bins[i], y_bins[i + 1]
            mask = (all_points[:, 1] >= y_low) & (all_points[:, 1] < y_high)

            if mask.sum() > 0:
                x_median = np.median(all_points[mask, 0])
                y_median = np.median(all_points[mask, 1])
                averaged_points.append((x_median, y_median))

        return averaged_points

    def _calculate_deviation(self, lanes1: List[Dict], lanes2: List[Dict]) -> float:
        """
        두 차선 집합 간의 편차 계산

        Returns:
            deviation: 평균 편차 (픽셀)
        """
        if lanes1 is None or lanes2 is None:
            return float('inf')

        if len(lanes1) == 0 or len(lanes2) == 0:
            return float('inf')

        # 차선 개수가 다르면 큰 편차
        if abs(len(lanes1) - len(lanes2)) > 2:
            return float('inf')

        # 각 차선 쌍의 평균 거리 계산
        total_deviation = 0
        num_pairs = 0

        for lane1 in lanes1:
            points1 = np.array(lane1['points'])

            # 가장 가까운 lane2 찾기
            min_dist = float('inf')
            for lane2 in lanes2:
                points2 = np.array(lane2['points'])

                # 두 차선 간의 평균 거리
                if len(points1) > 0 and len(points2) > 0:
                    dist_matrix = cdist(points1, points2)
                    avg_dist = dist_matrix.min(axis=1).mean()
                    min_dist = min(min_dist, avg_dist)

            total_deviation += min_dist
            num_pairs += 1

        return total_deviation / num_pairs if num_pairs > 0 else float('inf')

    def _blend_with_reference(self, current_lanes: List[Dict], reference_lanes: List[Dict], alpha: float = 0.3) -> List[Dict]:
        """
        현재 차선과 기준 차선을 가중 평균

        Args:
            current_lanes: 현재 차선들
            reference_lanes: 기준 차선들
            alpha: 현재 차선의 가중치 (0~1) - 낮을수록 reference 차선에 가까움

        Returns:
            blended_lanes: 혼합된 차선들
        """
        if reference_lanes is None or len(reference_lanes) == 0:
            return current_lanes

        if len(current_lanes) == 0:
            return reference_lanes

        # 차선 매칭: 각 현재 차선마다 가장 가까운 reference 차선 찾기
        blended_lanes = []

        for curr_lane in current_lanes:
            curr_points = np.array(curr_lane['points'])
            if len(curr_points) == 0:
                continue

            # 가장 가까운 reference 차선 찾기
            min_dist = float('inf')
            best_ref_lane = None

            for ref_lane in reference_lanes:
                ref_points = np.array(ref_lane['points'])
                if len(ref_points) == 0:
                    continue

                # 두 차선의 중심점 거리 계산
                curr_center = curr_points.mean(axis=0)
                ref_center = ref_points.mean(axis=0)
                dist = np.linalg.norm(curr_center - ref_center)

                if dist < min_dist:
                    min_dist = dist
                    best_ref_lane = ref_lane

            # 매칭된 reference 차선이 있으면 blending
            if best_ref_lane is not None and min_dist < 150:  # 150px 이내만 매칭
                blended_points = self._blend_lane_points(
                    curr_points,
                    np.array(best_ref_lane['points']),
                    alpha
                )

                blended_lanes.append({
                    'points': blended_points,
                    'lane_type': curr_lane['lane_type']  # 현재 차선 타입 유지
                })
            else:
                # 매칭 안되면 현재 차선 사용
                blended_lanes.append(curr_lane)

        return blended_lanes

    def _blend_lane_points(self, points1: np.ndarray, points2: np.ndarray, alpha: float) -> List[Tuple[float, float]]:
        """
        두 차선의 포인트를 가중 평균

        Args:
            points1: 현재 차선 포인트 (N, 2)
            points2: 기준 차선 포인트 (M, 2)
            alpha: points1의 가중치

        Returns:
            blended_points: 혼합된 포인트들
        """
        if len(points1) == 0:
            return [(p[0], p[1]) for p in points2]
        if len(points2) == 0:
            return [(p[0], p[1]) for p in points1]

        # Y 범위 계산
        y_min = max(points1[:, 1].min(), points2[:, 1].min())
        y_max = min(points1[:, 1].max(), points2[:, 1].max())

        if y_max <= y_min:
            return [(p[0], p[1]) for p in points1]

        # Y 값을 일정 간격으로 샘플링
        num_samples = min(50, int(y_max - y_min) // 5)
        if num_samples < 5:
            return [(p[0], p[1]) for p in points1]

        y_samples = np.linspace(y_min, y_max, num_samples)
        blended_points = []

        for y in y_samples:
            # points1에서 y에 가장 가까운 점 찾기
            idx1 = np.abs(points1[:, 1] - y).argmin()
            x1 = points1[idx1, 0]

            # points2에서 y에 가장 가까운 점 찾기
            idx2 = np.abs(points2[:, 1] - y).argmin()
            x2 = points2[idx2, 0]

            # 가중 평균
            x_blended = alpha * x1 + (1 - alpha) * x2
            blended_points.append((x_blended, y))

        return blended_points

    def reset(self):
        """초기화"""
        self.calibration_buffer.clear()
        self.reference_lanes = None
        self.is_calibrated = False
        self.frame_count = 0
        self.reference_used_count = 0

    def get_stats(self) -> Dict:
        """통계 반환"""
        reference_usage_rate = self.reference_used_count / self.frame_count if self.frame_count > 0 else 0
        return {
            'is_calibrated': self.is_calibrated,
            'frame_count': self.frame_count,
            'reference_used_count': self.reference_used_count,
            'reference_usage_rate': reference_usage_rate
        }
