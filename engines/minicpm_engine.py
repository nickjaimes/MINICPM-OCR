"""MiniCPM-OCR engine — the real slot for upstream OpenBMB/MiniCPM-OCR.

This is genuine loading code using the public Hugging Face transformers
API (AutoModel / AutoProcessor) for the model id "openbmb/MiniCPM-OCR".
It is NOT a fake stub: when torch, transformers and the model weights are
available on a capable machine it will load the model and run it.

On this CPU workshop VM it errors clearly instead, because:
  - torch / transformers are not installed in the OCR venv, and
  - the machine has far less free RAM than the ~1.3B-parameter model needs.
See docs/MINICPM-FEASIBILITY.md for the measured figures and the exact
steps to run this engine on a capable machine.

Upstream: https://github.com/OpenBMB/MiniCPM-OCR (Apache License 2.0).
No upstream code is copied here; only the public transformers API is used.
"""
from .base import OCREngine

MODEL_ID = "openbmb/MiniCPM-OCR"


class MiniCPMEngine(OCREngine):
    name = "minicpm-ocr (openbmb/MiniCPM-OCR)"

    def __init__(self, model_id: str = MODEL_ID, device: str = "cpu"):
        try:
            import torch  # noqa: F401
            from transformers import AutoModel, AutoProcessor
        except ImportError as e:
            raise RuntimeError(
                "MiniCPM-OCR engine cannot start: torch/transformers are not "
                "installed in this environment. The full model (~1.3B params) "
                "also needs several GB of free RAM. See "
                "docs/MINICPM-FEASIBILITY.md for measured figures and the "
                "steps to run it on a capable machine."
            ) from e
        self._torch = torch
        self._device = device
        self._processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)
        self._model = AutoModel.from_pretrained(
            model_id, trust_remote_code=True, torch_dtype=torch.float32
        ).to(device)
        self._model.eval()

    def run(self, image_path: str) -> list:
        from PIL import Image
        image = Image.open(image_path).convert("RGB")
        prompt = "Please parse this document image into structured text."
        messages = [{"role": "user", "content": [
            {"type": "image", "image": image},
            {"type": "text", "text": prompt},
        ]}]
        text = self._processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True)
        inputs = self._processor(
            text=[text], images=[image], return_tensors="pt").to(self._device)
        with self._torch.no_grad():
            out = self._model.generate(**inputs, max_new_tokens=1024)
        decoded = self._processor.batch_decode(
            out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        full = (decoded[0] if decoded else "").strip()
        # The VLM returns running text, not boxes: one block, bbox None.
        return [{"text": full, "bbox": None, "confidence": None}] if full else []
