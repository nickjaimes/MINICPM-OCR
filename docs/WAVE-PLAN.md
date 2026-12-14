# Wave plan — MINICPM-OCR

## Wave 1 — COMPLETE for this repository (Dec 15, 2026)

- [x] Working pipeline: `run_ocr.py` (image in → JSON blocks + Markdown out,
      PIL preprocessing: grayscale, autocontrast, 2x upscale for small images)
- [x] Pluggable engine slot (`engines/base.py`) with two engines
- [x] Working engine: rapidocr-onnxruntime — installed and actually run
- [x] MiniCPM engine slot: real transformers loading code, clear error when
      torch/model are absent (verified)
- [x] Two PIL-generated sample documents with ground truth
- [x] `test_pipeline.py` run for real: invoice 99.54% character accuracy,
      appointment note 100.00%, average 99.77% (see README)
- [x] Demo outputs saved under `samples/output/`
- [x] MiniCPM feasibility measured and written honestly
      (`docs/MINICPM-FEASIBILITY.md`)

## Next steps for this repository

- Run the MiniCPM engine on capable hardware (16 GB RAM or GPU) and record
  its real accuracy on the same two samples, side by side with RapidOCR.
- Add harder samples: a photographed (not rendered) page, a table, a curved
  or recaptured page, Japanese text.
- Table/formula structure output once the MiniCPM engine runs.

## Waves 2–3 of the wider program

Waves 2 and 3 cover the other multimodal foundation repositories in the
QUENNE multimodal program (vision, speech and fusion houses). Each follows
the same law as this wave: a working pipeline, a real run, measured numbers,
and honest labels — no claim without a run behind it.
