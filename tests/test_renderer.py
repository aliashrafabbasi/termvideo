"""Tests for ASCII frame rendering."""

import unittest

from termvideo.renderer import (ASCII_RAMP, HYBRID_RAMP, calculate_output_size, render_frame, render_hybrid_frame)


class TestRenderFrame(unittest.TestCase):
    def test_black_pixel_renders_as_space(self):
        self.assertEqual(render_frame(bytes([0]), 1, 1, 1, 1), " ")

    def test_white_pixel_renders_as_dense_character(self):
        self.assertEqual(render_frame(bytes([255]), 1, 1, 1, 1), "@")

    def test_frame_preserves_pixel_order(self):
        frame = bytes([0, 255, 128, 64])
        result = render_frame(frame, 2, 2, 2, 2).splitlines()
        expected = [
            ASCII_RAMP[0],
            ASCII_RAMP[-1],
            ASCII_RAMP[128 * (len(ASCII_RAMP) - 1) // 255],
            ASCII_RAMP[64 * (len(ASCII_RAMP) - 1) // 255],
        ]
        self.assertEqual("".join(result), "".join(expected))

    def test_rejects_incorrect_buffer_size(self):
        with self.assertRaises(ValueError):
            render_frame(bytes([0]), 2, 2, 2, 2)

    def test_rejects_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            render_frame(bytes([0]), 0, 1, 1, 1)


class TestCalculateOutputSize(unittest.TestCase):
    def test_preserves_landscape_aspect_ratio(self):
        self.assertEqual(
            calculate_output_size(1920, 1080, 212, 49),
            (174, 49),
        )

    def test_preserves_portrait_aspect_ratio(self):
        self.assertEqual(
            calculate_output_size(1080, 1920, 212, 49),
            (55, 49),
        )

    def test_rejects_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            calculate_output_size(1920, 1080, 0, 49)

    def test_rejects_non_positive_cell_aspect(self):
        with self.assertRaises(ValueError):
            calculate_output_size(1920, 1080, 212, 49, 0)


class TestRenderHybridFrame(unittest.TestCase):
    def test_uses_one_character_per_pixel(self):
        result = render_hybrid_frame(bytes([0, 255, 128, 64]), 2, 2)
        visible = result.replace("\x1b[0m", "")
        import re
        visible = re.sub(r"\x1b\[[0-9;]*m", "", visible)
        self.assertEqual(visible.splitlines(), [
            HYBRID_RAMP[0] + HYBRID_RAMP[-1],
            HYBRID_RAMP[round(128 * (len(HYBRID_RAMP) - 1) / 255)]
            + HYBRID_RAMP[round(64 * (len(HYBRID_RAMP) - 1) / 255)],
        ])

    def test_uses_green_truecolor_ansi(self):
        result = render_hybrid_frame(bytes([255]), 1, 1)
        self.assertIn("\x1b[38;2;255;255;255m", result)
        self.assertIn("@", result)

    def test_rejects_incorrect_buffer_size(self):
        with self.assertRaises(ValueError):
            render_hybrid_frame(bytes([0]), 2, 2)

    def test_rejects_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            render_hybrid_frame(bytes([0]), 0, 1)




if __name__ == "__main__":
    unittest.main()
