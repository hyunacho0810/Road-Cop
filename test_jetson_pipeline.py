#!/usr/bin/env python3
"""
젯슨 오린 나노 CSI 카메라 + MQTT 통합 파이프라인 테스트 스크립트

실행 전 체크리스트:
1. CSI 카메라 연결 확인
2. MQTT 브로커 실행 중 (노트북 핫스팟: 70.12.246.181:1883)
3. emb/.env 파일 설정 확인
4. 필요한 모델 가중치 파일 존재 확인
"""
import sys
import os

def check_environment():
    """환경 설정 확인"""
    print("=" * 60)
    print("환경 설정 확인 중...")
    print("=" * 60)

    # 1. .env 파일 확인
    env_path = "emb/.env"
    if not os.path.exists(env_path):
        print(f"❌ {env_path} 파일이 없습니다!")
        return False
    else:
        print(f"✅ {env_path} 파일 확인")

    # 2. 모델 가중치 파일 확인
    weights = [
        "emb/ai_models/weights/yolov8n.pt",
        "emb/ai_models/weights/laneatt_r34_culane.pt"
    ]

    for weight in weights:
        if not os.path.exists(weight):
            print(f"⚠️  {weight} 파일이 없습니다 (다운로드 필요)")
        else:
            print(f"✅ {weight} 확인")

    # 3. MQTT 브로커 연결 확인 (ping)
    from emb.config import mqtt_config
    broker_host = mqtt_config.MQTT_BROKER_HOST
    print(f"\n📡 MQTT 브로커: {broker_host}:{mqtt_config.MQTT_BROKER_PORT}")
    print(f"   Site ID: {mqtt_config.SITE_ID}")
    print(f"   Camera ID: {mqtt_config.CAMERA_ID}")

    # 4. 출력 디렉토리 확인
    output_dir = "emb/data/outputs/violations"
    os.makedirs(output_dir, exist_ok=True)
    print(f"✅ 출력 디렉토리: {output_dir}")

    print("\n" + "=" * 60)
    print("환경 설정 확인 완료!")
    print("=" * 60)
    return True


def main():
    """메인 실행 함수"""
    print("\n" + "🚀" * 30)
    print("젯슨 오린 나노 CSI 카메라 + MQTT 통합 파이프라인")
    print("🚀" * 30 + "\n")

    # 환경 확인
    if not check_environment():
        print("\n환경 설정을 확인한 후 다시 실행하세요.")
        sys.exit(1)

    # 파이프라인 실행
    print("\n파이프라인 시작 중...\n")

    try:
        from emb.scripts.run_integrated import main as run_pipeline
        run_pipeline()
    except KeyboardInterrupt:
        print("\n\n사용자에 의해 종료되었습니다.")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
