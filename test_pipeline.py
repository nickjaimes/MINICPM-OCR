#!/usr/bin/env python3
"""Run the pipeline on both samples and measure character-level accuracy.

Accuracy = 1 - (Levenshtein distance / max(len(gt), len(pred)))
computed on whitespace-normalised, case-sensitive full text.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = ["sample_invoice", "sample_appointment"]


def levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def norm(s: str) -> str:
    return " ".join(s.split())


def main():
    out_dir = os.path.join(HERE, "samples", "output")
    os.makedirs(out_dir, exist_ok=True)
    results = {}
    for name in SAMPLES:
        img = os.path.join(HERE, "samples", name + ".png")
        r = subprocess.run(
            [sys.executable, os.path.join(HERE, "run_ocr.py"), img,
             "--engine", "rapidocr", "--out-dir", out_dir],
            capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0:
            print(r.stderr)
            return 1
        with open(os.path.join(out_dir, name + ".ocr.json"), encoding="utf-8") as f:
            pred = json.load(f)["full_text"]
        with open(os.path.join(HERE, "samples", name + ".gt.txt"), encoding="utf-8") as f:
            gt = f.read()
        d = levenshtein(norm(gt), norm(pred))
        acc = 1.0 - d / max(len(norm(gt)), len(norm(pred)), 1)
        results[name] = acc
        print(f"{name}: char_accuracy={acc:.4f} edit_distance={d} "
              f"gt_chars={len(norm(gt))} pred_chars={len(norm(pred))}")
    avg = sum(results.values()) / len(results)
    print(f"AVERAGE char_accuracy={avg:.4f}")
    with open(os.path.join(out_dir, "test_results.json"), "w", encoding="utf-8") as f:
        json.dump({"per_sample": results, "average": avg}, f, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
