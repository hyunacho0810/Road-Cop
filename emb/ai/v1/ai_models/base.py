# emb/ai_models/base.py
from typing import Dict, Any
import numpy as np

class BaseDetector:
    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """returns dict with fixed keys (vehicles or lanes)"""
        raise NotImplementedError
