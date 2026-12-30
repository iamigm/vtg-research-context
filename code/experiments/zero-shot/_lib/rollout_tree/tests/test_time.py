"""CPU-only checks for grounding answer parsing and branch boundaries."""
import unittest

from rollout_tree.time import ROOT, advance


def parse(*pieces):
    state = ROOT
    for piece in pieces:
        state = advance(state, piece)
    return state


class TimeTest(unittest.TestCase):
    def test_tenths_and_group_edges(self):
        state = parse("The", " event", " happens", " in", " ", "2", "5")
        self.assertIsNone(state.group)
        state = advance(state, ".")
        self.assertEqual(state.group, "integer")
        self.assertIsNone(state.start)
        zero, one = advance(state, "0"), advance(state, "1")
        self.assertEqual((zero.group, zero.start), ("tenth", 25.0))
        self.assertEqual((one.group, one.start), ("tenth", 25.1))
        for piece in ("9", " -", " ", "2", "9", "."):
            one = advance(one, piece)
            self.assertIsNone(one.group)
            self.assertIsNone(one.pair)
        resolved = advance(one, "3")
        self.assertEqual(resolved.pair, (25.1, 29.3))
        for piece in ("9", " seconds", ".", "<|im_end|>"):
            self.assertEqual(advance(resolved, piece).pair, resolved.pair)

    def test_delimiters(self):
        state = parse("8", " seconds")
        self.assertEqual((state.group, state.start), ("integer", 8.0))
        state = advance(state, " -")
        self.assertIsNone(state.group)
        for piece in (" ", "1", "4"):
            state = advance(state, piece)
            self.assertIsNone(state.pair)
        for end in (" seconds", "s", "]", "<|im_end|>", "<|endoftext|>", ""):
            self.assertEqual(advance(state, end).pair, (8, 14))
        self.assertEqual(parse(*"8-14.", "<|im_end|>").pair, (8, 14))

    def test_delimiter_units_and_known_start(self):
        self.assertEqual(parse("14", " seconds", " -", " 15", " minutes").pair, (14, 900))
        self.assertEqual(parse("1", " hour", " -", " 3", " hours").pair, (3600, 10800))
        self.assertEqual(parse("1 - 2.5", " minutes").pair, (1, 2.5))
        invalid = parse("8", " -", "<|im_end|>")
        self.assertTrue(invalid.invalid)
        self.assertEqual(invalid.start, 8)

    def test_clock_and_text(self):
        cases = {
            "The event happens in 1:20 - 1:25 seconds.": (80, 85),
            "The event happens in 1:20.0 - 1:21.0 seconds.": (80, 81),
            "Clip 2: The event happens in 0:59.97 – 1:01.12": (59.9, 61.1),
            "01:03:05.2 to 01:04:07": (3785.2, 3847),
            "start: .5, end: 3.49": (0.5, 3.4),
            "This happened from 17.0 to 17.0": (17, 17),
            "The event happens in 28 - 12 seconds.": (28, 12),
            "[-2.98, -1.65]": (-2.9, -1.6),
            "2.00 - 4.19": (2, 4.1),
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse(*text, "").pair, expected)
                self.assertEqual(parse(text, "").pair, expected)

    def test_incomplete_and_invalid(self):
        for text in ("Awaiting answer", "1:30 - ", "6.8", "0:2", "7 - 8:"):
            state = parse(*text)
            self.assertIsNone(state.pair)
            self.assertFalse(state.invalid)
            self.assertTrue(advance(state, "<|im_end|>").invalid)
        for text in ("1:70 - 1:71", "1 - 1:60.5", "01:60:10 - 01:01:20"):
            self.assertTrue(parse(*text, "").invalid)


if __name__ == "__main__":
    unittest.main()
