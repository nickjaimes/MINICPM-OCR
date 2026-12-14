"""Base interface for OCR engines.

Every engine returns a list of blocks:
    {"text": str, "bbox": [x0, y0, x1, y1] or None, "confidence": float or None}
in reading order (top-to-bottom, left-to-right as the engine reports them).
"""
from abc import ABC, abstractmethod


class OCREngine(ABC):
    name = "base"

    @abstractmethod
    def run(self, image_path: str) -> list:
        """Run OCR on an image file and return a list of block dicts."""
        raise NotImplementedError
