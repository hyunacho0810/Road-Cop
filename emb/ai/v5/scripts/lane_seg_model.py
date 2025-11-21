"""
LaneSeg U-Net 모델 클래스 정의
Jetson Orin Nano TensorRT 변환용

이 파일은 U-Net segmentation 모델의 전체 구조를 포함합니다.
의존성: PyTorch만 필요
"""
import torch
import torch.nn as nn
import torch.nn.functional as F


class DoubleConv(nn.Module):
    """
    U-Net의 기본 빌딩 블록: (Conv2d → BatchNorm → ReLU) x 2

    Args:
        in_channels: 입력 채널 수
        out_channels: 출력 채널 수
    """
    def __init__(self, in_channels: int, out_channels: int):
        super().__init__()
        self.double_conv = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        return self.double_conv(x)


class UNet(nn.Module):
    """
    U-Net Segmentation 모델
    차선 검출을 위한 5-class semantic segmentation

    Architecture:
        - Encoder: 4단계 다운샘플링 (MaxPool2d)
        - Bottleneck: 1024 channels
        - Decoder: 4단계 업샘플링 (ConvTranspose2d) + Skip connections

    Args:
        n_channels: 입력 채널 수 (기본값: 3 for RGB)
        n_classes: 출력 클래스 수 (기본값: 5)
            - 0: background
            - 1: white_solid
            - 2: white_dotted
            - 3: yellow_solid
            - 4: yellow_dotted

    Input shape: (batch, 3, 360, 640)
    Output shape: (batch, 5, 360, 640)
    """

    def __init__(self, n_channels: int = 3, n_classes: int = 5):
        super(UNet, self).__init__()

        self.n_channels = n_channels
        self.n_classes = n_classes

        # ===== Encoder (Contracting Path) =====
        # Input: (B, 3, 360, 640)
        self.inc = DoubleConv(n_channels, 64)  # → (B, 64, 360, 640)

        self.down1 = nn.Sequential(
            nn.MaxPool2d(2),               # → (B, 64, 180, 320)
            DoubleConv(64, 128)            # → (B, 128, 180, 320)
        )

        self.down2 = nn.Sequential(
            nn.MaxPool2d(2),               # → (B, 128, 90, 160)
            DoubleConv(128, 256)           # → (B, 256, 90, 160)
        )

        self.down3 = nn.Sequential(
            nn.MaxPool2d(2),               # → (B, 256, 45, 80)
            DoubleConv(256, 512)           # → (B, 512, 45, 80)
        )

        self.down4 = nn.Sequential(
            nn.MaxPool2d(2),               # → (B, 512, 22, 40)
            DoubleConv(512, 1024)          # → (B, 1024, 22, 40) - Bottleneck
        )

        # ===== Decoder (Expansive Path) =====
        self.up1 = nn.ConvTranspose2d(1024, 512, kernel_size=2, stride=2)  # → (B, 512, 44, 80)
        self.conv1 = DoubleConv(1024, 512)  # 512 + 512 from skip connection

        self.up2 = nn.ConvTranspose2d(512, 256, kernel_size=2, stride=2)   # → (B, 256, 88, 160)
        self.conv2 = DoubleConv(512, 256)   # 256 + 256 from skip connection

        self.up3 = nn.ConvTranspose2d(256, 128, kernel_size=2, stride=2)   # → (B, 128, 176, 320)
        self.conv3 = DoubleConv(256, 128)   # 128 + 128 from skip connection

        self.up4 = nn.ConvTranspose2d(128, 64, kernel_size=2, stride=2)    # → (B, 64, 352, 640)
        self.conv4 = DoubleConv(128, 64)    # 64 + 64 from skip connection

        # ===== Output Layer =====
        self.outc = nn.Conv2d(64, n_classes, kernel_size=1)  # → (B, 5, 360, 640)

    def forward(self, x):
        """
        Forward pass with skip connections

        Args:
            x: Input tensor (batch, 3, 360, 640)

        Returns:
            logits: Output tensor (batch, 5, 360, 640)
        """
        # Encoder
        x1 = self.inc(x)      # (B, 64, 360, 640)
        x2 = self.down1(x1)   # (B, 128, 180, 320)
        x3 = self.down2(x2)   # (B, 256, 90, 160)
        x4 = self.down3(x3)   # (B, 512, 45, 80)
        x5 = self.down4(x4)   # (B, 1024, 22, 40)

        # Decoder with skip connections
        # Stage 1: Upsample + concat with x4
        x = self.up1(x5)  # (B, 512, 44, 80)

        # Pad to match x4 size (45, 80)
        diffY = x4.size()[2] - x.size()[2]
        diffX = x4.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])

        x = torch.cat([x, x4], dim=1)  # (B, 1024, 45, 80)
        x = self.conv1(x)              # (B, 512, 45, 80)

        # Stage 2: Upsample + concat with x3
        x = self.up2(x)  # (B, 256, 90, 160)

        diffY = x3.size()[2] - x.size()[2]
        diffX = x3.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])

        x = torch.cat([x, x3], dim=1)  # (B, 512, 90, 160)
        x = self.conv2(x)              # (B, 256, 90, 160)

        # Stage 3: Upsample + concat with x2
        x = self.up3(x)  # (B, 128, 180, 320)

        diffY = x2.size()[2] - x.size()[2]
        diffX = x2.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])

        x = torch.cat([x, x2], dim=1)  # (B, 256, 180, 320)
        x = self.conv3(x)              # (B, 128, 180, 320)

        # Stage 4: Upsample + concat with x1
        x = self.up4(x)  # (B, 64, 360, 640)

        diffY = x1.size()[2] - x.size()[2]
        diffX = x1.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])

        x = torch.cat([x, x1], dim=1)  # (B, 128, 360, 640)
        x = self.conv4(x)              # (B, 64, 360, 640)

        # Output layer
        logits = self.outc(x)  # (B, 5, 360, 640)

        return logits


def get_model_info(model: UNet) -> dict:
    """
    모델 정보 출력

    Args:
        model: UNet 모델 인스턴스

    Returns:
        dict: 모델 정보
    """
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)

    return {
        'model_name': 'U-Net Segmentation',
        'input_channels': model.n_channels,
        'output_classes': model.n_classes,
        'total_parameters': total_params,
        'trainable_parameters': trainable_params,
        'model_size_mb': total_params * 4 / (1024 ** 2),  # float32 기준
    }


if __name__ == "__main__":
    # 모델 테스트
    print("=" * 70)
    print("U-Net Lane Segmentation 모델 테스트")
    print("=" * 70)

    # 모델 생성
    model = UNet(n_channels=3, n_classes=5)
    model.eval()

    # 모델 정보 출력
    info = get_model_info(model)
    print("\n[모델 정보]")
    for key, value in info.items():
        print(f"  {key}: {value}")

    # 더미 입력으로 forward pass 테스트
    print("\n[Forward Pass 테스트]")
    dummy_input = torch.randn(1, 3, 360, 640)
    print(f"  입력 shape: {dummy_input.shape}")

    with torch.no_grad():
        output = model(dummy_input)

    print(f"  출력 shape: {output.shape}")
    print(f"  예상 shape: torch.Size([1, 5, 360, 640])")
    print(f"  테스트 결과: {'✓ PASS' if output.shape == (1, 5, 360, 640) else '✗ FAIL'}")

    print("\n" + "=" * 70)
    print("모델 클래스 정의 완료!")
    print("=" * 70)
