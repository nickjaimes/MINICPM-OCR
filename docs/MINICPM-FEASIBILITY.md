# MiniCPM-OCR — feasibility on this workshop VM

**Verdict: the full upstream MiniCPM-OCR model was NOT run on this machine.
The engine slot is wired with real loading code; the run itself needs a
bigger machine. This page says exactly why, with measured numbers.**

## Measured memory (Dec 15, 2026, before the build)

From `/proc/meminfo` on the build VM:

- `MemTotal: 8,189,844 kB` (~7.8 GiB — a shared cell, not a private machine)
- `MemAvailable: 401,792 kB` (~0.39 GiB free at measurement time)

## Why the full model was not run here

- MiniCPM-OCR is a ~1.3B-parameter vision-language model. In float32 the
  weights alone are ~5 GB; even in float16 they are ~2.6 GB, before the
  processor, activations and the Python/torch runtime.
- It needs `torch` + `transformers` installed (several GB of packages) and
  several GB of free RAM at run time.
- This VM had ~0.39 GiB available — roughly ten times too little. Attempting
  the download and load here would have failed or frozen the shared cell, so
  it was not attempted. No result in this repository claims a MiniCPM run.

## What IS wired

`engines/minicpm_engine.py` contains real loading code using only the public
Hugging Face transformers API (`AutoModel` / `AutoProcessor`, model id
`openbmb/MiniCPM-OCR`). When torch/transformers are absent it raises a clear
error pointing here — verified on this VM on Dec 15, 2026.

## Exact steps to run it on a capable machine

Needs: ~16 GB RAM (or an 8 GB+ GPU), ~10 GB free disk, Python 3.10+.

```bash
python3 -m venv venv && source venv/bin/activate
pip install torch transformers Pillow
# from this repository:
python run_ocr.py your-document.png --engine minicpm --out-dir out/
```

The MiniCPM engine returns the model's structured text as a single block
(VLM output carries no bounding boxes, so `bbox` is null — stated plainly,
not invented).

## What ran here instead

The working demo engine is **rapidocr-onnxruntime** (ONNX, CPU, small
models), which fits easily in this VM. See the README for its measured
accuracy on the two sample documents.
