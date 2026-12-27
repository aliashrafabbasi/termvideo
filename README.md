<div align="center">

# TERMVIDEO

### Video playback, reimagined for the terminal.

A lightweight monochrome ASCII video player built with Python and FFmpeg.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FFmpeg](https://img.shields.io/badge/Powered%20by-FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/Version-0.1.0-blue?style=for-the-badge)](https://github.com/aliashrafabbasi/termvideo/releases)

**Turn ordinary video frames into monochrome character-based visuals.**

</div>

---

## Overview

**TermVideo** is a terminal-based video player that transforms conventional video frames into monochrome ASCII visuals.

Instead of displaying traditional pixels, TermVideo maps grayscale intensity to character density and uses ANSI truecolor escape sequences to reproduce brightness directly in the terminal.

The result is a minimal, character-based video playback experience without requiring a traditional graphical video player.

Built as an exploration of Python, video decoding, image processing, terminal rendering, and real-time playback.

## Features

- **ASCII Video Rendering** — Convert grayscale video frames into character-based visuals.
- **Monochrome Output** — Display frames using varying grayscale intensities.
- **ANSI Truecolor** — Use RGB terminal escape sequences for brightness control.
- **FFmpeg Integration** — Decode video frames through FFmpeg.
- **Video Metadata** — Retrieve source dimensions and frame-rate information using FFprobe.
- **Aspect-Ratio Preservation** — Calculate output dimensions for terminal cells.
- **Continuous Playback** — Loop video playback until interrupted.
- **Terminal Management** — Handle cursor visibility, screen clearing, and terminal restoration.
- **Lightweight Dependencies** — No third-party Python runtime dependencies.

## How It Works

TermVideo follows a straightforward processing pipeline:

```mermaid
flowchart TD
    A["Video File"] --> B["CLI Entry Point"]
    B --> C["Playback Controller"]
    C --> D["FFprobe"]
    D --> E["Video Metadata"]
    E --> F["FFmpeg Decoder"]
    F --> G["Grayscale Frame Data"]
    G --> H["Frame Renderer"]
    H --> I["ASCII Character Mapping"]
    I --> J["ANSI Truecolor Output"]
    J --> K["Terminal Display"]
    K --> C

    style A fill:#263238,color:#fff
    style K fill:#263238,color:#fff
```

### Processing Pipeline

| Stage | Responsibility |
|---|---|
| CLI | Accept video paths and command-line options |
| FFprobe | Retrieve video metadata |
| Decoder | Extract grayscale frame data |
| Playback | Coordinate frame timing and continuous playback |
| Renderer | Convert pixel intensity into ASCII characters |
| Terminal | Display formatted frames and manage terminal state |

## Architecture

TermVideo uses a small, modular Python package structure.

```text
termvideo/
├── src/
│   └── termvideo/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── decoder.py
│       ├── playback.py
│       └── renderer.py
│
├── tests/
│   ├── test_playback.py
│   └── test_renderer.py
│
├── .gitignore
├── LICENSE
├── README.md
└── pyproject.toml
```

### Module Responsibilities

- `cli.py` — Command-line interface and argument handling.
- `decoder.py` — FFprobe metadata extraction and FFmpeg grayscale decoding.
- `playback.py` — Playback coordination, timing, looping, and terminal session management.
- `renderer.py` — Frame sizing, grayscale-to-character mapping, and terminal rendering.
- `__main__.py` — Enables execution through Python's module interface.
- `__init__.py` — Package initialization and version information.

## Requirements

Before installing TermVideo, make sure you have:

- Python 3.11 or newer.
- FFmpeg.
- FFprobe (usually included with FFmpeg).
- A terminal that supports ANSI escape sequences and truecolor output.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/aliashrafabbasi/termvideo.git
cd termvideo
```

### 2. Install FFmpeg

**Arch Linux**

```bash
sudo pacman -S ffmpeg
```

**Ubuntu / Debian**

```bash
sudo apt update
sudo apt install ffmpeg
```

**Fedora**

```bash
sudo dnf install ffmpeg
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

### 4. Install TermVideo

```bash
python -m pip install .
```

## Usage

After installation, run TermVideo with a video file:

```bash
termvideo /path/to/video.mp4
```

Alternatively, execute it directly as a Python module from the source directory:

```bash
PYTHONPATH=src python -m termvideo /path/to/video.mp4
```

Check the installed version:

```bash
termvideo --version
```

### Playback Controls

| Action | Control |
|---|---|
| Start playback | Run the command |
| Stop playback | `Ctrl + C` |

Playback continues in a loop until interrupted.

## Development

To work on the project locally:

```bash
git clone https://github.com/aliashrafabbasi/termvideo.git
cd termvideo

python -m venv .venv
source .venv/bin/activate

python -m pip install -e .
```

### Run Tests

The project uses Python's built-in `unittest` framework.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Technical Details

### Grayscale-to-ASCII Rendering

Each grayscale pixel is mapped to a character according to its intensity.

- Darker pixels map to lighter-density characters.
- Brighter pixels map to denser characters.
- ANSI truecolor sequences provide grayscale brightness levels.

### Video Decoding

FFmpeg handles video decoding and frame extraction. FFprobe provides metadata such as source width, height, and frame rate.

### Terminal Rendering

Frames are formatted and positioned within the available terminal dimensions. Terminal state is managed during playback to provide a clean exit and restore the cursor and screen.

## Roadmap

Potential areas for future development:

- [ ] Improved character-resolution rendering.
- [ ] More configurable contrast and brightness controls.
- [ ] Playback speed configuration.
- [ ] Support for additional rendering modes.
- [ ] Improved performance for high-resolution videos.
- [ ] Better terminal-size adaptation.
- [ ] Additional automated decoder tests.
- [ ] Packaging and distribution improvements.

## Contributing

Contributions, suggestions, and bug reports are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Run the test suite.
5. Submit a pull request.

Please keep contributions focused, maintainable, and consistent with the existing project structure.

## License

TermVideo is distributed under the **MIT License**. See [LICENSE](LICENSE) for details.

---

<div align="center">

**Built with Python, FFmpeg, and curiosity.**

*Making the terminal a little more visual.*

</div>
