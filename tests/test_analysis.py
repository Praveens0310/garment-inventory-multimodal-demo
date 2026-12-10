"""Tests for the garment inventory multimodal demo (Python logic only).

Stdlib unittest — no third-party test runner needed.
Run:  python3 -m unittest discover -s tests -v

The JS inventory filters are verified separately with node --check and a
small node harness over the same filter logic (see tests/filter_logic.js).
"""

import math
import os
import struct
import sys
import tempfile
import unittest
import wave

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from analysis import (  # noqa: E402
    analyse_audio,
    analyse_image,
    combine_record,
    lexicon_sentiment,
    quality_subscores,
)


def _write_wav(path, samples, sample_rate=16000):
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in samples))


class TestLexiconSentiment(unittest.TestCase):
    def test_positive_text_scores_positive(self):
        r = lexicon_sentiment("I loved the soft, beautiful fabric. Excellent and comfortable.")
        self.assertEqual(r["label"], "positive")
        self.assertGreater(r["score"], 0)
        self.assertGreaterEqual(r["positive_hits"], 3)
        self.assertEqual(r["negative_hits"], 0)

    def test_negative_text_scores_negative(self):
        r = lexicon_sentiment("Poor stitching, rough and scratchy. Very disappointing and flimsy.")
        self.assertEqual(r["label"], "negative")
        self.assertLess(r["score"], 0)
        self.assertGreaterEqual(r["negative_hits"], 3)

    def test_neutral_text_scores_near_zero(self):
        r = lexicon_sentiment("The garment arrived on Tuesday in a box.")
        self.assertEqual(r["label"], "neutral")
        self.assertLessEqual(abs(r["score"]), 0.05)

    def test_labelled_lexicon_based_not_trained_ml(self):
        r = lexicon_sentiment("great")
        self.assertIn("lexicon", r["method"].lower())
        self.assertIn("not a trained", r["method"].lower())


class TestImageAnalysis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _solid(self, colour, name):
        p = os.path.join(self.dir, name)
        Image.new("RGB", (100, 60), colour).save(p)
        return p

    def test_solid_red_dominant_colour_is_red_and_no_contrast(self):
        r = analyse_image(self._solid((255, 0, 0), "red.png"))
        self.assertTrue(r["dominant_colour"].lower().startswith("#f"))
        self.assertAlmostEqual(r["mean_brightness"], 0.299 * 255, delta=2)
        self.assertAlmostEqual(r["contrast_stddev"], 0, delta=0.01)

    def test_white_is_bright_black_is_dark(self):
        white = analyse_image(self._solid((255, 255, 255), "w.png"))
        black = analyse_image(self._solid((0, 0, 0), "b.png"))
        self.assertGreater(white["mean_brightness"], 250)
        self.assertLess(black["mean_brightness"], 1)
        self.assertGreater(white["mean_brightness"], black["mean_brightness"])

    def test_half_black_half_white_has_high_contrast(self):
        p = os.path.join(self.dir, "half.png")
        img = Image.new("RGB", (100, 60), (0, 0, 0))
        img.paste(Image.new("RGB", (50, 60), (255, 255, 255)), (50, 0))
        img.save(p)
        r = analyse_image(p)
        self.assertAlmostEqual(r["mean_brightness"], 127.5, delta=2)
        self.assertGreater(r["contrast_stddev"], 100)


class TestAudioAnalysis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _wav(self, name, samples):
        p = os.path.join(self.dir, name)
        _write_wav(p, samples)
        return p

    def test_silence_has_zero_rms_and_full_silence_ratio(self):
        r = analyse_audio(self._wav("silence.wav", [0.0] * 16000))
        self.assertAlmostEqual(r["duration_seconds"], 1.0, delta=0.01)
        self.assertAlmostEqual(r["rms_volume"], 0.0, delta=1e-6)
        self.assertAlmostEqual(r["silence_ratio"], 1.0, delta=0.01)

    def test_constant_tone_rms_matches_amplitude(self):
        amp = 0.5
        samples = [amp * math.sin(2 * math.pi * 440 * i / 16000) for i in range(16000)]
        r = analyse_audio(self._wav("tone.wav", samples))
        self.assertAlmostEqual(r["duration_seconds"], 1.0, delta=0.01)
        # RMS of a sine wave is amplitude / sqrt(2)
        self.assertAlmostEqual(r["rms_volume"], amp / math.sqrt(2), delta=0.02)
        self.assertAlmostEqual(r["silence_ratio"], 0.0, delta=0.01)

    def test_half_silence_has_silence_ratio_near_half(self):
        tone = [0.5 * math.sin(2 * math.pi * 440 * i / 16000) for i in range(8000)]
        r = analyse_audio(self._wav("half.wav", tone + [0.0] * 8000))
        self.assertAlmostEqual(r["duration_seconds"], 1.0, delta=0.01)
        self.assertAlmostEqual(r["silence_ratio"], 0.5, delta=0.05)

    def test_audio_result_says_not_transcription(self):
        r = analyse_audio(self._wav("x.wav", [0.0] * 1600))
        self.assertIn("NOT transcription", r["note"])


class TestQualityScore(unittest.TestCase):
    def test_detailed_relevant_useful_text_scores_full_marks(self):
        text = (
            "I loved the soft cotton fabric and the rich teal colour of this kurta. "
            "The stitching feels sturdy and the fit is comfortable and flattering, "
            "with smooth seams and a neat collar. The colour stayed vibrant after "
            "washing and the buttons feel durable and well attached."
        )
        sentiment = lexicon_sentiment(text)
        q = quality_subscores(
            text, sentiment, [{"dominant_colour": "#008080"}], {"silence_ratio": 0.3}
        )
        self.assertEqual(q["total"], 6)
        self.assertEqual((q["detail"], q["relevance"], q["usefulness"]), (2, 2, 2))
        self.assertEqual(q["max"], 6)

    def test_short_vague_text_scores_low(self):
        text = "It was ok."
        q = quality_subscores(text, lexicon_sentiment(text), None, None)
        self.assertLessEqual(q["total"], 1)
        self.assertEqual(q["detail"], 0)
        self.assertEqual(q["relevance"], 0)

    def test_score_is_bounded_0_to_6(self):
        for text in ["", "great " * 50, "bad " * 50]:
            q = quality_subscores(
                text, lexicon_sentiment(text), [{"x": 1}], {"silence_ratio": 0.0}
            )
            self.assertGreaterEqual(q["total"], 0)
            self.assertLessEqual(q["total"], 6)


class TestCombineRecord(unittest.TestCase):
    def test_combine_record_produces_single_score(self):
        with tempfile.TemporaryDirectory() as d:
            img = os.path.join(d, "solid.png")
            Image.new("RGB", (100, 60), (0, 128, 128)).save(img)
            wav = os.path.join(d, "s.wav")
            tone = [0.5 * math.sin(2 * math.pi * 440 * i / 16000) for i in range(16000)]
            _write_wav(wav, tone + [0.0] * 8000)
            text = (
                "I loved the soft cotton fabric and the rich teal colour of this kurta. "
                "The stitching feels sturdy and the fit is comfortable and flattering."
            )
            rec = combine_record(text, [img], wav)
        self.assertEqual(rec["record_id"], "MM-001")
        self.assertIn("SYNTHETIC", rec["note"])
        self.assertEqual(len(rec["image"]), 1)
        self.assertAlmostEqual(rec["audio"]["duration_seconds"], 1.5, delta=0.01)
        self.assertGreaterEqual(rec["quality_score"]["total"], 0)
        self.assertLessEqual(rec["quality_score"]["total"], 6)


if __name__ == "__main__":
    unittest.main()
