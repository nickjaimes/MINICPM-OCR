#!/usr/bin/env python3
"""MINICPM-OCR document-parsing pipeline (our own code, Apache 2.0 spirit).

Usage:
    python run_ocr.py IMAGE [--engine rapidocr|minicpm] [--out-dir DIR]

Output: <name>.ocr.json (structured blocks) and <name>.ocr.md (Markdown).
Preprocessing: grayscale + autocontrast via PIL; images whose smaller side
is under 800 px are upscaled 2x with LANCZOS to help the OCR engine.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageOps


def preprocess(src: str, work_dir: str) -> str:
    img = Image.open(src)
    img = img.convert("L")
    img = ImageOps.autocontrast(img)
    w, h = img.size
    if min(w, h) < 800:
        img = img.resize((w * 2, h * 2), Image.LANCZOS)
    out = os.path.join(work_dir, "preprocessed.png")
    img.save(out)
    return out


def get_engine(name: str):
    if name == "rapidocr":
        from engines.rapidocr_engine import RapidOCREngine
        return RapidOCREngine()
    if name == "minicpm":
        from engines.minicpm_engine import MiniCPMEngine
        return MiniCPMEngine()
    raise ValueError(f"unknown engine: {name}")


def to_markdown(image_path: str, engine_name: str, blocks: list) -> str:
    lines = [f"# OCR result — {os.path.basename(image_path)}", "",
             f"Engine: {engine_name}", "", "---", ""]
    for b in blocks:
        lines.append(b["text"])
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the OCR pipeline on one image.")
    ap.add_argument("image")
    ap.add_argument("--engine", default="rapidocr", choices=["rapidocr", "minicpm"])
    ap.add_argument("--out-dir", default=".")
    args = ap.parse_args(argv)

    os.makedirs(args.out_dir, exist_ok=True)
    work = os.path.join(args.out_dir, ".work")
    os.makedirs(work, exist_ok=True)
    prepared = preprocess(args.image, work)

    engine = get_engine(args.engine)
    blocks = engine.run(prepared)

    stem = os.path.splitext(os.path.basename(args.image))[0]
    result = {
        "source_image": os.path.basename(args.image),
        "engine": engine.name,
        "block_count": len(blocks),
        "blocks": [
            {"order": i + 1, "text": b["text"], "bbox": b["bbox"],
             "confidence": b.get("confidence")}
            for i, b in enumerate(blocks)
        ],
        "full_text": "\n".join(b["text"] for b in blocks),
    }
    json_path = os.path.join(args.out_dir, stem + ".ocr.json")
    md_path = os.path.join(args.out_dir, stem + ".ocr.md")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(to_markdown(args.image, engine.name, blocks))
    print(f"engine={engine.name} blocks={len(blocks)}")
    print(f"json={json_path}")
    print(f"md={md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
