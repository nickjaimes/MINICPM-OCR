"""RapidOCR engine — the working engine for this edition.

Uses rapidocr-onnxruntime (Apache 2.0, ONNX models, CPU-friendly).
Install: pip install rapidocr-onnxruntime
"""
import os

from .base import OCREngine


class RapidOCREngine(OCREngine):
    name = "rapidocr-onnxruntime"

    def __init__(self):
        try:
            from rapidocr_onnxruntime import RapidOCR
        except ImportError as e:
            raise RuntimeError(
                "rapidocr-onnxruntime is not installed. "
                "Install it with: pip install rapidocr-onnxruntime"
            ) from e
        self._engine = RapidOCR()

    def run(self, image_path: str) -> list:
        result, _elapsed = self._engine(image_path)
        blocks = []
        if not result:
            return blocks
        for item in result:
            # RapidOCR item: [box(4 points), text, confidence]
            box, text, conf = item[0], item[1], item[2]
            xs = [p[0] for p in box]
            ys = [p[1] for p in box]
            blocks.append({
                "text": text,
                "bbox": [int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))],
                "confidence": round(float(conf), 4),
            })
        # Reading order: sort by top edge, then left edge (rows grouped by ~line height)
        blocks.sort(key=lambda b: (round(b["bbox"][1] / 20.0), b["bbox"][0]))
        return blocks
