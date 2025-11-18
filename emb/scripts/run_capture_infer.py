from emb.src.camera.csi_capture import CsiConfig 
from emb.src.core.pipeline import InferencePipeline

if __name__ == "__main__":
    cfg = CsiConfig(sensor_id=0, width=1280, height=720, fps=15, flip_method=0)
    pipeline = InferencePipeline(cfg)
    pipeline.run()
