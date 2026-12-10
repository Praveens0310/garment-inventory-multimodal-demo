# Garment Inventory Tracker + Multimodal Feedback Demo

A static GitHub Pages web app built by Praveen Saxena as a portfolio demo for a
**Data Analyst Intern** role in fashion research (garment inventory
coordination, reviewer assignments, session scheduling, and analysing
text / audio / image feedback).

Live demo: https://praveens0310.github.io/garment-inventory-multimodal-demo/

## What it is

1. **Inventory tracker** (`index.html`) — a table of a synthetic garment
   inventory (12 garments: id, type, size, colour, condition, status, assigned
   reviewer, session date) with working filters (by type / status / reviewer)
   and text search, plus an **assignment view** (garments grouped by reviewer)
   and a **session schedule view** (sessions grouped by date). All client-side
   JavaScript; works offline from the single page.
2. **Multimodal feedback demo** (`multimodal.html`) — ONE combined multimodal
   feedback record (MM-001) with a single quality score, built from three
   precomputed analyses:
   - **Text:** sentiment via a small lexicon scorer — labelled plainly as
     lexicon-based, **not** a trained ML model. Sample: 53 tokens,
     10 positive / 0 negative hits, score **+0.1887 (positive)**.
   - **Image:** three synthetic swatch images generated with PIL (solid /
     patterned colour blocks), analysed with PIL/numpy for dominant colour,
     mean brightness and contrast.
   - **Audio:** a short synthetic WAV (tone bursts + silence gaps), analysed
     with the `wave` module + numpy for duration, RMS volume and silence
     ratio. **Feature analysis ONLY — this is NOT transcription.**
   - **Quality score: 6 / 6** on a 0–6 rubric — detail 2/2, relevance 2/2,
     usefulness 2/2. Rubric idea reused from the sibling
     feedback-quality-analyzer project.

## Measured numbers (real outputs of the scripts in `scripts/`)

| Swatch | Dominant colour | Mean brightness (/255) | Contrast (std-dev) |
|---|---|---|---|
| swatch_teal.png (solid teal) | #088888 | 89.73 | 0.00 |
| swatch_coral.png (coral + white stripes) | #f87858 | 192.60 | 45.16 |
| swatch_navy.png (navy + light grid) | #080888 | 51.08 | 74.88 |

| Audio | Value |
|---|---|
| File | sample_feedback.wav (16 kHz, mono) |
| Duration | 3.00 s |
| RMS volume | 0.3464 |
| Silence ratio | 0.3333 |

## How to run / view

**View online:** https://praveens0310.github.io/garment-inventory-multimodal-demo/

**Run locally (no build step):**

```bash
git clone https://github.com/Praveens0310/garment-inventory-multimodal-demo.git
cd garment-inventory-multimodal-demo
python3 -m http.server 8000   # then open http://localhost:8000
```

Or just open `index.html` in a browser (the multimodal page falls back to an
embedded copy of the analysis if `assets/analysis.json` cannot be fetched).

**Regenerate the samples and analysis:**

```bash
python3 scripts/generate_samples.py   # writes assets/*.png, *.wav, analysis.json
```

**Run the tests:**

```bash
python3 -m unittest discover -s tests -t . -v   # 15 tests, Python logic
node tests/filter_logic.js                       # JS filter/grouping assertions
```

## Files

```
index.html                  Inventory tracker (filters, search, assignment + schedule views)
multimodal.html             Multimodal feedback record MM-001 (fetches assets/analysis.json)
app.js                      Inventory data + filter/grouping logic (pure functions, node-testable)
assets/
  swatch_teal.png           Synthetic swatch — solid teal (PIL)
  swatch_coral.png          Synthetic swatch — coral + white stripes (PIL)
  swatch_navy.png           Synthetic swatch — navy + light grid (PIL)
  sample_feedback.wav       Synthetic audio — tone bursts + silence gaps
  analysis.json             Precomputed analysis the multimodal page displays
scripts/
  analysis.py               Lexicon sentiment, image + audio analysis, quality-score combination
  generate_samples.py       Generates the synthetic images/audio and writes analysis.json
tests/
  test_analysis.py          15 unittest tests (text / image / audio / quality score / combined record)
  filter_logic.js           Node assertions for the JS filter/grouping logic
```

## What this does NOT evidence

- **All garments, reviewers and sessions are fictional samples.** There is no
  real garment inventory, no real employer, no real review sessions.
- **No real garment-domain employment** — this is a demo built from invented
  data, not work done for a fashion company.
- **No real participants** — the reviewer names are invented; the feedback
  text was written for the demo.
- **No real audio transcription** — the audio is a synthetic tone WAV and the
  analysis measures duration / RMS / silence only. No speech is recognised.
- **No video analysis** and **no production system** — a static single-page
  demo with precomputed numbers, not a deployed service.
