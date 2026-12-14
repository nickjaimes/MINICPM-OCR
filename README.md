# MINICPM-OCR

A document-parsing pipeline: photograph or scan in, structured text out —
JSON blocks with bounding boxes and reading order, plus a Markdown rendering.

## Status

**Working edition — pipeline with pluggable engine.**

The pipeline runs today with the **rapidocr-onnxruntime** engine. The
upstream MiniCPM-OCR model has a real, wired engine slot but was **not run
on the build machine** — it needs far more memory than that VM had free
(measured ~0.39 GiB available; see `docs/MINICPM-FEASIBILITY.md`).

## Measured demo results (real run, Dec 15, 2026)

Two sample documents were generated with PIL, with known ground-truth text,
and parsed by `test_pipeline.py` using rapidocr-onnxruntime:

| Sample | Character accuracy |
|---|---|
| Invoice-like document | **99.54%** (1 wrong character: "No." read as "N0.") |
| Appointment-note document | **100.00%** |
| **Average** | **99.77%** |

Honest ceiling: these are clean, rendered documents — the easy case. Real
photographs, curved pages, tables and Japanese text are untested here and
will score lower. Demo outputs are in `samples/output/`.

## How to run

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python make_samples.py            # regenerate the sample documents
python test_pipeline.py           # run the pipeline + accuracy test
python run_ocr.py your-photo.jpg --out-dir out/
```

Outputs: `<name>.ocr.json` (blocks with text, bounding boxes, confidence,
reading order) and `<name>.ocr.md`.

## Engines (pluggable)

- `engines/rapidocr_engine.py` — **the working engine**: RapidOCR on
  ONNX Runtime (Apache 2.0), CPU-friendly, gives text + boxes + confidence.
- `engines/minicpm_engine.py` — **the MiniCPM slot**: real loading code for
  upstream `openbmb/MiniCPM-OCR` via the public transformers API
  (`AutoModel`/`AutoProcessor`). Guarded: without torch/transformers and
  several GB of free RAM it stops with a clear error instead of pretending.
  Status: **wired, not run here** — why, and how to run it on a capable
  machine: `docs/MINICPM-FEASIBILITY.md`.

## The QUENNE direction

Reading the page is the first step of MY TUTOR, and reading the sign is the
first step of MY TOUR GUIDE. A small, honest OCR pipeline like this is the
kind of ingredient a future on-device edition of both would want.

## Ours vs upstream

- **Ours:** the pipeline (`run_ocr.py`), the engine interface, both engine
  adapters, the sample generator, the accuracy test, and these docs —
  written for this repository, no upstream code copied.
- **Upstream (not ours):** the MiniCPM-OCR model and project by OpenBMB.

## Upstream credit

- **Upstream project:** MiniCPM-OCR (OpenBMB)
- **Upstream home:** https://github.com/OpenBMB/MiniCPM-OCR
- **Upstream license:** Apache License 2.0

All credit for the upstream work belongs to its authors. Nothing here
presents their work as ours. The upstream license must be read and followed
in full before any use of the upstream model.

## In this repository

- `run_ocr.py` — the pipeline CLI
- `engines/` — pluggable engines (base interface, RapidOCR, MiniCPM slot)
- `make_samples.py`, `test_pipeline.py` — samples + measured accuracy test
- `samples/` — sample documents, ground truth, and real demo outputs
- `docs/MINICPM-FEASIBILITY.md` — measured memory, why the big model was
  not run here, exact steps for a capable machine
- `docs/WAVE-PLAN.md` — Wave 1 record and next steps
- `docs/FOUNDATION-NOTES.md` — the founding notes this edition grew from
- `LICENSE-NOTE.md` — whose words are whose, in plain language

---

*Founded by Nick Santiago · QUENNE Initiative · December 14, 2026.
Working edition built December 15, 2026.*
