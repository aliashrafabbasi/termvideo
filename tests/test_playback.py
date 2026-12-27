"""Tests for terminal playback management."""

import io
import os
import unittest
from contextlib import nullcontext
from unittest.mock import patch

import termvideo.playback as playback
from termvideo.decoder import VideoInfo

from termvideo.playback import format_terminal_frame, play_video, terminal_session


class FakeTerminal(io.StringIO):
    def isatty(self):
        return True


class TestTerminalSession(unittest.TestCase):
    def test_initializes_and_restores_terminal(self):
        stream = FakeTerminal()

        with terminal_session(stream):
            output = stream.getvalue()
            self.assertIn("\x1b[?1049h", output)
            self.assertIn("\x1b[?25l", output)
            self.assertIn("\x1b[40m\x1b[97m", output)

        output = stream.getvalue()
        self.assertIn("\x1b[?25h", output)
        self.assertIn("\x1b[?1049l", output)
        self.assertTrue(output.endswith("\x1b[?1049l"))

    def test_restores_terminal_after_exception(self):
        stream = FakeTerminal()

        with self.assertRaises(RuntimeError):
            with terminal_session(stream):
                raise RuntimeError("Test exception")

        self.assertTrue(stream.getvalue().endswith("\x1b[?1049l"))

    def test_rejects_non_interactive_stream(self):
        with self.assertRaises(RuntimeError):
            with terminal_session(io.StringIO()):
                pass


class TestFormatTerminalFrame(unittest.TestCase):
    def test_centers_frame_in_terminal(self):
        result = format_terminal_frame("ABC\nDEF", 10, 6)

        self.assertIn("\x1b[3;4HABC\x1b[K", result)
        self.assertIn("\x1b[4;4HDEF\x1b[K", result)
        self.assertTrue(result.endswith("\x1b[J"))

    def test_rejects_empty_frame(self):
        with self.assertRaises(ValueError):
            format_terminal_frame("", 10, 6)

    def test_rejects_non_positive_terminal_dimensions(self):
        with self.assertRaises(ValueError):
            format_terminal_frame("ABC", 0, 6)

    def test_rejects_frame_larger_than_terminal(self):
        with self.assertRaises(ValueError):
            format_terminal_frame("TOO WIDE", 5, 6)


class TestPlayVideo(unittest.TestCase):
    def test_loops_video_until_interrupted(self):
        stream = FakeTerminal()
        frame = bytes([0, 255])
        decode_calls = 0

        def fake_decode(*args):
            nonlocal decode_calls
            decode_calls += 1
            if decode_calls == 3:
                raise KeyboardInterrupt
            return iter([frame])

        with (
            patch.object(
                playback, "probe_video",
                return_value=VideoInfo(width=2, height=1, fps=2.0),
            ),
            patch.object(
                playback, "iter_grayscale_frames",
                side_effect=fake_decode,
            ),
            patch.object(
                playback, "terminal_session",
                return_value=nullcontext(),
            ),
            patch.object(
                playback.shutil, "get_terminal_size",
                return_value=os.terminal_size((2, 2)),
            ),
            patch.object(
                playback.time, "perf_counter",
                side_effect=[0.0, 0.0, 1.0, 1.0, 2.0],
            ),
            patch.object(playback.time, "sleep") as sleep,
            patch.object(playback.sys, "stdout", stream),
        ):
            with self.assertRaises(KeyboardInterrupt):
                play_video("sample.mp4")

        self.assertEqual(decode_calls, 3)
        self.assertEqual(stream.getvalue().count("\x1b[1;1H"), 2)
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(sleep.call_args_list[0].args, (0.5,))



if __name__ == "__main__":
    unittest.main()
