"""
프레임 버퍼: 위반 전후 2초 영상 생성을 위한 프레임 저장
"""
import numpy as np
from collections import deque
from typing import List, Dict, Optional, Tuple
import cv2


class FrameBuffer:
    """
    순환 버퍼로 최근 N 프레임 유지
    위반 발생 시 앞 2초 + 뒤 2초 = 총 4초 영상 생성
    """

    def __init__(self,
                 buffer_seconds: float = 2.0,
                 fps: float = 15.0):
        """
        Args:
            buffer_seconds: 버퍼 크기 (초)
            fps: 프레임 레이트
        """
        self.buffer_seconds = buffer_seconds
        self.fps = fps
        self.buffer_size = int(buffer_seconds * fps)  # 30 프레임

        # 버퍼 (최근 30 프레임)
        self.frames: deque = deque(maxlen=self.buffer_size)
        self.frame_indices: deque = deque(maxlen=self.buffer_size)
        self.tracks: deque = deque(maxlen=self.buffer_size)  # track 정보 추가

        # 현재 프레임 인덱스
        self.current_frame_idx = 0

        print(f"📦 FrameBuffer 초기화")
        print(f"  - Buffer: {buffer_seconds}초 ({self.buffer_size} 프레임)")
        print(f"  - FPS: {fps}")
    
    def add_frame(self, frame: np.ndarray, frame_idx: int, tracks: Optional[List] = None):
        """
        프레임 추가

        Args:
            frame: BGR 이미지
            frame_idx: 프레임 인덱스
            tracks: track 정보 리스트
        """
        self.frames.append(frame.copy())
        self.frame_indices.append(frame_idx)
        self.tracks.append(tracks if tracks is not None else [])
        self.current_frame_idx = frame_idx
    
    def get_violation_clip(self,
                          violation_frame_idx: int,
                          future_frames: Optional[List[Tuple[np.ndarray, int, List]]] = None) -> Tuple[List[np.ndarray], List[List]]:
        """
        위반 프레임 기준 앞뒤 2초 클립 생성

        Args:
            violation_frame_idx: 위반 발생 프레임
            future_frames: 위반 후 수집할 프레임들 [(frame, idx, tracks), ...]

        Returns:
            (clip_frames, clip_tracks): 총 60 프레임 (앞 30 + 뒤 30) 및 각 프레임의 track 정보
        """
        clip_frames = []
        clip_tracks = []

        # 1. 과거 프레임 (버퍼에서)
        past_frames = []
        past_tracks = []
        for i, idx in enumerate(self.frame_indices):
            if idx <= violation_frame_idx:
                past_frames.append(self.frames[i])
                past_tracks.append(self.tracks[i])

        # 최근 30개만
        past_frames = past_frames[-self.buffer_size:]
        past_tracks = past_tracks[-self.buffer_size:]

        # 2. 위반 프레임 찾기
        violation_frame = None
        for i, idx in enumerate(self.frame_indices):
            if idx == violation_frame_idx:
                violation_frame = self.frames[i]
                break

        if violation_frame is None:
            print(f"⚠️  위반 프레임을 찾을 수 없음: {violation_frame_idx}")
            return [], []

        # 3. 미래 프레임 (전달받은 것 사용)
        future_frames_only = []
        future_tracks_only = []
        if future_frames:
            for frame, idx, tracks in future_frames:
                if idx > violation_frame_idx:
                    future_frames_only.append(frame)
                    future_tracks_only.append(tracks)

        # 최대 30개만
        future_frames_only = future_frames_only[:self.buffer_size]
        future_tracks_only = future_tracks_only[:self.buffer_size]

        # 4. 결합
        clip_frames = past_frames + future_frames_only
        clip_tracks = past_tracks + future_tracks_only

        print(f"📹 Clip 생성: {len(past_frames)} past + {len(future_frames_only)} future = {len(clip_frames)} total")

        return clip_frames, clip_tracks
    
    def get_frames_around(self,
                         center_frame_idx: int,
                         before: int = 30,
                         after: int = 30) -> List[np.ndarray]:
        """
        특정 프레임 주변 프레임 가져오기
        
        Args:
            center_frame_idx: 중심 프레임
            before: 이전 프레임 개수
            after: 이후 프레임 개수
        
        Returns:
            frames: 프레임 리스트
        """
        result = []
        
        for i, idx in enumerate(self.frame_indices):
            if center_frame_idx - before <= idx <= center_frame_idx + after:
                result.append(self.frames[i])
        
        return result
    
    def clear(self):
        """버퍼 초기화"""
        self.frames.clear()
        self.frame_indices.clear()
        self.tracks.clear()
        self.current_frame_idx = 0
    
    def get_buffer_info(self) -> Dict:
        """버퍼 정보 반환"""
        return {
            'buffer_size': self.buffer_size,
            'current_count': len(self.frames),
            'current_frame_idx': self.current_frame_idx,
            'oldest_frame_idx': self.frame_indices[0] if self.frame_indices else None,
            'newest_frame_idx': self.frame_indices[-1] if self.frame_indices else None
        }


class FutureFrameCollector:
    """
    위반 발생 후 미래 프레임 수집
    """
    
    def __init__(self, fps: float = 15.0, collect_seconds: float = 2.0):
        """
        Args:
            fps: 프레임 레이트
            collect_seconds: 수집할 시간 (초)
        """
        self.fps = fps
        self.collect_seconds = collect_seconds
        self.collect_count = int(collect_seconds * fps)  # 30 프레임
        
        # 수집 중인 위반들
        self.active_collections: Dict[int, Dict] = {}  # violation_id -> 수집 상태

        # 완료된 수집들 (산출물 생성 전까지 보관)
        self.completed_collections: Dict[int, Dict] = {}  # violation_id -> 완료된 수집

        self._violation_id_counter = 0
    
    def start_collection(self, violation_frame_idx: int) -> int:
        """
        미래 프레임 수집 시작

        Args:
            violation_frame_idx: 위반 프레임

        Returns:
            violation_id: 수집 ID
        """
        violation_id = self._violation_id_counter
        self._violation_id_counter += 1

        self.active_collections[violation_id] = {
            'violation_frame_idx': violation_frame_idx,
            'frames': [],
            'frame_indices': [],
            'tracks': [],  # track 정보 추가
            'target_count': self.collect_count
        }

        return violation_id
    
    def add_frame(self, frame: np.ndarray, frame_idx: int, tracks: Optional[List] = None):
        """
        프레임 추가 (모든 활성 수집에)

        Args:
            frame: BGR 이미지
            frame_idx: 프레임 인덱스
            tracks: track 정보 리스트
        """
        completed = []

        for vid, collection in self.active_collections.items():
            # 위반 이후 프레임만 수집
            if frame_idx > collection['violation_frame_idx']:
                collection['frames'].append(frame.copy())
                collection['frame_indices'].append(frame_idx)
                collection['tracks'].append(tracks if tracks is not None else [])

                # 목표 개수 달성
                if len(collection['frames']) >= collection['target_count']:
                    completed.append(vid)

        # 완료된 수집을 completed_collections로 이동
        for vid in completed:
            self.completed_collections[vid] = self.active_collections[vid]
            del self.active_collections[vid]
    
    def get_collection(self, violation_id: int) -> Optional[List[Tuple[np.ndarray, int, List]]]:
        """
        수집된 프레임 가져오기

        Returns:
            frames: [(frame, frame_idx, tracks), ...] 또는 None
        """
        # 먼저 완료된 수집에서 찾기
        if violation_id in self.completed_collections:
            collection = self.completed_collections[violation_id]
        elif violation_id in self.active_collections:
            collection = self.active_collections[violation_id]
        else:
            return None

        result = []
        for frame, idx, tracks in zip(collection['frames'], collection['frame_indices'], collection['tracks']):
            result.append((frame, idx, tracks))

        return result
    
    def is_complete(self, violation_id: int) -> bool:
        """수집 완료 여부"""
        # 완료된 수집에 있으면 True
        if violation_id in self.completed_collections:
            return True

        # 활성 수집에서 확인
        if violation_id in self.active_collections:
            collection = self.active_collections[violation_id]
            return len(collection['frames']) >= collection['target_count']

        return False
    
    def get_active_count(self) -> int:
        """활성 수집 개수"""
        return len(self.active_collections)

    def remove_collection(self, violation_id: int):
        """
        완료된 수집 제거 (산출물 생성 후 호출)

        Args:
            violation_id: 제거할 수집 ID
        """
        if violation_id in self.completed_collections:
            del self.completed_collections[violation_id]
        elif violation_id in self.active_collections:
            del self.active_collections[violation_id]


