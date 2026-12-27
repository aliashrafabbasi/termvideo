"""Command-line interface for termvideo."""

import argparse
import subprocess
from pathlib import Path

from termvideo import __version__
from termvideo.playback import play_video


def main() -> None:
    """Run the termvideo command-line interface."""
    parser = argparse.ArgumentParser(
        prog="termvideo",
        description="Play monochrome ASCII videos in your terminal.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "video",
        type=Path,
        help="Path to the video file.",
    )

    args = parser.parse_args()

    try:
        play_video(args.video)
    except KeyboardInterrupt:
        pass
    except (
        OSError,
        RuntimeError,
        ValueError,
        subprocess.CalledProcessError,
    ) as exc:
        parser.exit(1, f"{parser.prog}: error: {exc}\\n")
