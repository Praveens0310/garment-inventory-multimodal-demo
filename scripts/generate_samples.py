"""Generate the SYNTHETIC sample assets and compute their analysis.

Outputs (all synthetic — labelled as such on the pages and in the README):
  assets/swatch_teal.png   — solid teal colour block
  assets/swatch_coral.png  — coral with white horizontal stripes
  assets/swatch_navy.png   — navy with a light grid check
  assets/sample_feedback.wav — tone bursts separated by silence gaps
  assets/analysis.json     — the precomputed analysis the pages display

Run:  python3 scripts/generate_samples.py
"""

import json
import math
import os
import struct
import wave

from PIL import Image, ImageDraw

from analysis import combine_record

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")

# The single synthetic text feedback sample (fictional reviewer, fictional garment).
SAMPLE_TEXT = (
    "I loved the soft cotton fabric and the rich teal colour of this kurta. "
    "The stitching feels sturdy and the fit is comfortable and flattering, "
    "with smooth seams and a neat collar. The colour stayed vibrant after "
    "washing and the buttons feel durable. Overall an excellent, well-made "
    "garment that I would happily recommend."
)


def make_swatch_teal(path):
    img = Image.new("RGB", (240, 160), (0, 128, 128))
    img.save(path)


def make_swatch_coral(path):
    img = Image.new("RGB", (240, 160), (255, 127, 80))
    draw = ImageDraw.Draw(img)
    for y in range(0, 160, 32):
        draw.rectangle([0, y, 240, y + 10], fill=(255, 255, 255))
    img.save(path)


def make_swatch_navy(path):
    img = Image.new("RGB", (240, 160), (0, 0, 128))
    draw = ImageDraw.Draw(img)
    for x in range(0, 240, 30):
        draw.line([x, 0, x, 160], fill=(173, 216, 230), width=3)
    for y in range(0, 160, 30):
        draw.line([0, y, 240, y], fill=(173, 216, 230), width=3)
    img.save(path)


def make_sample_wav(path, sample_rate=16000, duration=3.0):
    """Tone bursts (440 Hz, then 660 Hz) separated by silence gaps.

    Synthetic by construction: no voice, no speech, no real recording.
    """
    frames = []
    total = int(sample_rate * duration)
    for i in range(total):
        t = i / sample_rate
        if t < 1.0:
            amp = 0.6 * math.sin(2 * math.pi * 440 * t)
        elif t < 1.5:
            amp = 0.0  # silence gap
        elif t < 2.5:
            amp = 0.6 * math.sin(2 * math.pi * 660 * t)
        else:
            amp = 0.0  # silence gap
        frames.append(struct.pack("<h", int(amp * 32767)))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"".join(frames))


def main():
    os.makedirs(ASSETS, exist_ok=True)
    teal = os.path.join(ASSETS, "swatch_teal.png")
    coral = os.path.join(ASSETS, "swatch_coral.png")
    navy = os.path.join(ASSETS, "swatch_navy.png")
    wav = os.path.join(ASSETS, "sample_feedback.wav")
    make_swatch_teal(teal)
    make_swatch_coral(coral)
    make_swatch_navy(navy)
    make_sample_wav(wav)
    record = combine_record(SAMPLE_TEXT, [teal, coral, navy], wav)
    out = os.path.join(ASSETS, "analysis.json")
    with open(out, "w") as f:
        json.dump(record, f, indent=2)
    print(json.dumps(record, indent=2))
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
