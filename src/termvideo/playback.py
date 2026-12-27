"""Terminal-based ASCII video playback."""

import re
import shutil
import sys
import time
from pathlib import Path
from contextlib import contextmanager
from typing import Iterator, TextIO

from termvideo.decoder import iter_grayscale_frames, probe_video
from termvideo.renderer import calculate_output_size, render_hybrid_frame


def format_terminal_frame(
    frame: str,
    terminal_width: int,
    terminal_height: int,
) -> str:
    """Position an ASCII frame in the center of the terminal."""
    if terminal_width <= 0 or terminal_height <= 0:
        raise ValueError("Terminal dimensions must be positive.")

    lines = frame.splitlines()
    if not lines:
        raise ValueError("Frame cannot be empty.")

    frame_width = max(len(re.sub(r"\x1b\[[0-9;]*m", "", line)) for line in lines)
    frame_height = len(lines)

    if frame_width > terminal_width or frame_height > terminal_height:
        raise ValueError("Frame exceeds terminal dimensions.")

    left = (terminal_width - frame_width) // 2
    top = (terminal_height - frame_height) // 2

    output = []
    for index, line in enumerate(lines):
        row = top + index + 1
        column = left + 1
        output.append(
            f"\x1b[{row};{column}H{line.ljust(frame_width)}\x1b[K"
        )

    output.append("\x1b[J")
    return "".join(output)


@contextmanager
def terminal_session(stream: TextIO | None = None) -> Iterator[None]:
    """Prepare the terminal for playback and restore it afterward."""
    if stream is None:
        stream = sys.stdout
    if not stream.isatty():
        raise RuntimeError("Video playback requires an interactive terminal.")

    try:
        stream.write("\x1b[?1049h")
        stream.write("\x1b[2J")
        stream.write("\x1b[?25l")
        stream.write("\x1b[40m\x1b[97m")
        stream.flush()
        yield
    finally:
        stream.write("\x1b[0m")
        stream.write("\x1b[?25h")
        stream.write("\x1b[?1049l")
        stream.flush()



def play_video(path: str | Path) -> None:
    """Decode and continuously loop a video as centered monochrome ASCII."""
    info = probe_video(path)
    frame_duration = 1.0 / info.fps

    with terminal_session():
        while True:
            next_frame_time = time.perf_counter()
            terminal_size = shutil.get_terminal_size(fallback=(80, 24))
            dimensions = (terminal_size.columns, terminal_size.lines)

            output_width, output_height = calculate_output_size(
                info.width,
                info.height,
                dimensions[0],
                dimensions[1],
                cell_aspect=1.7,
            )

            for raw_frame in iter_grayscale_frames(
                path, info, output_width, output_height
            ):
                ascii_frame = render_hybrid_frame(
                    raw_frame,
                    output_width,
                    output_height,
                )

                sys.stdout.write(
                    format_terminal_frame(ascii_frame, *dimensions)
                )
                sys.stdout.flush()

                next_frame_time += frame_duration
                delay = next_frame_time - time.perf_counter()

                if delay > 0:
                    time.sleep(delay)
                elif delay < -frame_duration:
                    next_frame_time = time.perf_counter()
