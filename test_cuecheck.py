import unittest

from cuecheck import check


def cue(start, end, text="Hi"):
    return f"00:00:{start},000 --> 00:00:{end},000\n{text}"


def codes(*blocks, **limits):
    return [x["code"] for x in check("\n\n".join(blocks), **limits)]


class CaptionTests(unittest.TestCase):
    def test_adjacent_and_exact_limits(self):
        self.assertEqual(codes(cue("00", "01"), cue("01", "02"),
                               duration_ms=2000, max_cps=2), [])

    def test_nested_overlap(self):
        self.assertEqual(codes(cue("00", "09"), cue("01", "02"),
                               cue("03", "04")), ["overlap", "overlap"])

    def test_bom_crlf(self):
        self.assertEqual(check("\ufeff1\r\n" + cue("00", "01", "你好\r\nworld")), [])

    def test_bad_times(self):
        self.assertEqual(codes("1", cue("00", "60"), cue("02", "02")),
                         ["timing", "timing", "interval"])

    def test_multiple_findings(self):
        self.assertEqual(codes(cue("00", "01"), duration_ms=999, max_cps=1),
                         ["overrun", "speed"])

    def test_missing_text_and_empty_file(self):
        self.assertEqual(codes(cue("00", "01", "")), ["text"])
        self.assertEqual(codes(" "), ["empty"])

    def test_order(self):
        self.assertEqual(codes(cue("03", "04"), cue("00", "01")), ["order"])
