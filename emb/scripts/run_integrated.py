"""
통합 위반 탐지 파이프라인 실행 스크립트
"""
from emb.src.camera.csi_capture import CsiConfig
from emb.src.core.integrated_pipeline import IntegratedPipeline


def main():
    # 카메라 설정
    cfg = CsiConfig(
        sensor_id=0,        # CAM0
        width=1280,
        height=720,
        fps=15,             # 목표 15 FPS
        flip_method=0       # 회전 없음
    )

    # 파이프라인 생성
    pipeline = IntegratedPipeline(
        cfg=cfg,
        max_queue=5,
        enable_plate_detection=True,   # 번호판 인식 활성화
        enable_clip_saving=True,        # 영상 저장 활성화
        enable_display=True,            # 화면 출력 활성화
        output_dir="emb/data/outputs/violations"
    )

    # 실행
    pipeline.run()


if __name__ == "__main__":
    main()
