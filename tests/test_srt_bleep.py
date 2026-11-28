import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import srt_bleep as sb

SAMPLE = """1
00:00:01,000 --> 00:00:03,000
What the fuck was that?

2
00:00:03,500 --> 00:00:05,000
That's some Bullshit, man.

3
00:00:05,000 --> 00:00:06,000
Clean line here.
"""


class TestSrtBleep(unittest.TestCase):
    def test_parse(self):
        cues = sb.parse_srt(SAMPLE)
        self.assertEqual(len(cues), 3)
        self.assertEqual(cues[0].start_ms, 1000)
        self.assertEqual(cues[1].end_ms, 5000)

    def test_censor_stars(self):
        cues = sb.parse_srt(SAMPLE)
        bleeps = sb.censor(cues, sb.DEFAULT_WORDS, "stars")
        self.assertEqual(len(bleeps), 2)
        self.assertIn("f***", cues[0].text)
        self.assertIn("B*******", cues[1].text)
        self.assertEqual(cues[2].text, "Clean line here.")

    def test_bleep_time_inside_cue(self):
        cues = sb.parse_srt(SAMPLE)
        bleeps = sb.censor(cues, sb.DEFAULT_WORDS)
        for b in bleeps:
            cue = cues[b.cue - 1]
            self.assertGreaterEqual(b.start_ms, cue.start_ms)
            self.assertLessEqual(b.start_ms, cue.end_ms)

    def test_no_partial_matches(self):
        cues = sb.parse_srt("1\n00:00:00,000 --> 00:00:01,000\nclass assessment\n")
        self.assertEqual(sb.censor(cues, sb.DEFAULT_WORDS), [])

    def test_roundtrip_format(self):
        self.assertEqual(sb.fmt_ms(3_723_045), "01:02:03,045")


if __name__ == "__main__":
    unittest.main()
