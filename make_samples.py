#!/usr/bin/env python3
"""Generate two sample document images with PIL + known ground truth.

Sample 1: invoice-like document. Sample 2: appointment-note-like document.
Ground truth (.txt) holds the exact lines drawn, one per line.
"""
import os
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples")
os.makedirs(OUT, exist_ok=True)


def draw_doc(path, title, lines, w=1000, line_h=52):
    h = 140 + line_h * len(lines) + 60
    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    ft = ImageFont.truetype(BOLD, 40)
    fb = ImageFont.truetype(BOLD, 30)
    fr = ImageFont.truetype(REG, 30)
    d.text((60, 50), title, fill="black", font=ft)
    d.line([(60, 115), (w - 60, 115)], fill="black", width=3)
    y = 150
    for text, bold in lines:
        d.text((60, y), text, fill="black", font=fb if bold else fr)
        y += line_h
    img.save(path)
    return [title] + [t for t, _ in lines]


def main():
    inv = draw_doc(
        os.path.join(OUT, "sample_invoice.png"),
        "INVOICE No. 2026-001",
        [
            ("SAFWAY SUPPLY CO.", True),
            ("Date: December 15, 2026", False),
            ("Item: Elevator Panel A - Qty 2 - 4500 yen", False),
            ("Item: Safety Gloves - Qty 10 - 1200 yen", False),
            ("Subtotal: 5700 yen", False),
            ("Tax: 570 yen", False),
            ("TOTAL: 6270 yen", True),
            ("Thank you for your order.", False),
        ])
    note = draw_doc(
        os.path.join(OUT, "sample_appointment.png"),
        "APPOINTMENT NOTE",
        [
            ("Patient: Nick Santiago", False),
            ("Clinic: Asaka Satellite Hospital", False),
            ("Date: Monday February 8, 2027", False),
            ("Time: 9:30 AM", False),
            ("Reason: Monthly check-up", False),
            ("Bring: Insurance card and medicine list", False),
            ("Note: Arrive 15 minutes early.", False),
        ])
    for name, lines in [("sample_invoice", inv), ("sample_appointment", note)]:
        with open(os.path.join(OUT, name + ".gt.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(name, "lines:", len(lines))


if __name__ == "__main__":
    main()
