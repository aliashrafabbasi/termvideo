"""FFmpeg-based grayscale video decoding."""

import json
import shutil
import subprocess
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Iterator


@dataclass(frozen=True)
class VideoInfo:
    """Basic metadata for a video stream."""

    width: int
    height: int
    fps: float


def probe_video(path: str | Path) -> VideoInfo:
    """Read video dimensions and frame rate using FFprobe."""
    if not Path(path).is_file():
        raise FileNotFoundError(f"Video file not found: {path}")
    if shutil.which("ffprobe") is None:
        raise RuntimeError("FFprobe is not installed or not in PATH.")

    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,avg_frame_rate",
            "-of", "json", str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    streams = json.loads(result.stdout).get("streams", [])
    if not streams:
        raise ValueError("The file contains no video stream.")

    stream = streams[0]
    rate = stream.get("avg_frame_rate", "0/0")
    try:
        fps = float(Fraction(rate))
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    if fps <= 0:
        fps = 24.0

    width = int(stream["width"])
    height = int(stream["height"])
    if width <= 0 or height <= 0:
        raise ValueError("Video dimensions are invalid.")

    return VideoInfo(width=width, height=height, fps=fps)


def iter_grayscale_frames(
    path: str | Path,
    info: VideoInfo,
    output_width: int | None = None,
    output_height: int | None = None,
) -> Iterator[bytes]:
    """Yield one grayscale frame at a time from FFmpeg."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("FFmpeg is not installed or not in PATH.")

    target_width = output_width or info.width
    target_height = output_height or info.height

    if target_width <= 0 or target_height <= 0:
        raise ValueError("Output dimensions must be positive.")

    frame_size = target_width * target_height
    video_filter = (
        "format=gray,"
        "eq=contrast=1.38:brightness=0.025:gamma=0.82,"
        f"scale={target_width}:{target_height}:flags=lanczos,"
        "cas=strength=0.85"
    )

    process = subprocess.Popen(
        [
            "ffmpeg", "-nostdin", "-v", "error",
            "-noautorotate", "-i", str(path),
            "-map", "0:v:0",
            "-vf", video_filter,
            "-fps_mode", "passthrough",
            "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    try:
        if process.stdout is None:
            raise RuntimeError("Could not open FFmpeg output stream.")
        while True:
            chunks = bytearray()
            while len(chunks) < frame_size:
                chunk = process.stdout.read(frame_size - len(chunks))
                if not chunk:
                    break
                chunks.extend(chunk)
            if not chunks:
                break
            if len(chunks) != frame_size:
                raise RuntimeError("FFmpeg returned an incomplete video frame.")
            yield bytes(chunks)

        return_code = process.wait()
        if return_code != 0:
            raise RuntimeError(
                f"FFmpeg decoding failed (exit code {return_code})."
            )
    finally:
        if process.stdout is not None:
            process.stdout.close()
        if process.poll() is None:
            process.terminate()
            process.wait()
