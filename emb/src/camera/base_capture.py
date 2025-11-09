# src/camera/base_capture.py
"""
비디오 캡처 추상 베이스 클래스
CSI 카메라, HLS 스트림, 파일 등 다양한 소스를 통합 처리
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, Tuple
import numpy as np


class BaseCapture(ABC):
    """비디오 캡처 추상 베이스 클래스"""

    @abstractmethod
    def open(self) -> None:
        """
        캡처 소스 열기

        Raises:
            RuntimeError: 소스 열기 실패 시
        """
        pass

    @abstractmethod
    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        프레임 읽기

        Returns:
            Tuple[bool, Optional[np.ndarray]]: (성공 여부, 프레임)
            - 성공 시: (True, frame)
            - 실패 시: (False, None)
        """
        pass

    @abstractmethod
    def close(self) -> None:
        """캡처 소스 닫기"""
        pass

    def __enter__(self) -> BaseCapture:
        """컨텍스트 매니저 진입"""
        self.open()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """컨텍스트 매니저 종료"""
        self.close()
