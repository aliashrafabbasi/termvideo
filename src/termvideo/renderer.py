"""Grayscale-to-ASCII frame rendering."""

ASCII_RAMP = ' .\'`^",:;Il!i~+_-?][}{1)(|\\/*tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B$@'


def calculate_output_size(
    source_width: int,
    source_height: int,
    terminal_width: int,
    terminal_height: int,
    cell_aspect: float = 2.0,
) -> tuple[int, int]:
    """Calculate an aspect-correct frame size for terminal cells."""
    if min(source_width, source_height, terminal_width, terminal_height) <= 0:
        raise ValueError("All dimensions must be positive.")
    if cell_aspect <= 0:
        raise ValueError("Cell aspect ratio must be positive.")

    aspect = source_width / source_height
    output_width = min(terminal_width, int(terminal_height * cell_aspect * aspect))
    output_height = min(terminal_height, round(output_width / aspect / cell_aspect))

    return max(1, output_width), max(1, output_height)


def render_frame(
    frame: bytes,
    width: int,
    height: int,
    output_width: int,
    output_height: int,
) -> str:
    """Convert grayscale pixels into contrast-adjusted ASCII."""
    if width <= 0 or height <= 0:
        raise ValueError("Source dimensions must be positive.")
    if output_width <= 0 or output_height <= 0:
        raise ValueError("Output dimensions must be positive.")
    if len(frame) != width * height:
        raise ValueError("Frame buffer size does not match its dimensions.")

    pixels = []
    histogram = [0] * 256

    for output_y in range(output_height):
        source_y = (output_y + 0.5) * height / output_height - 0.5
        y0 = max(0, min(height - 1, int(source_y)))
        y1 = min(height - 1, y0 + 1)
        fy = max(0.0, min(1.0, source_y - y0))

        row = []
        for output_x in range(output_width):
            source_x = (output_x + 0.5) * width / output_width - 0.5
            x0 = max(0, min(width - 1, int(source_x)))
            x1 = min(width - 1, x0 + 1)
            fx = max(0.0, min(1.0, source_x - x0))

            top_left = frame[y0 * width + x0]
            top_right = frame[y0 * width + x1]
            bottom_left = frame[y1 * width + x0]
            bottom_right = frame[y1 * width + x1]

            top = top_left * (1 - fx) + top_right * fx
            bottom = bottom_left * (1 - fx) + bottom_right * fx
            luminance = round(top * (1 - fy) + bottom * fy)

            row.append(luminance)
            histogram[luminance] += 1

        pixels.append(row)

    total = output_width * output_height

    def percentile(target: float) -> int:
        threshold = round((total - 1) * target)
        cumulative = 0
        for value, count in enumerate(histogram):
            cumulative += count
            if cumulative > threshold:
                return value
        return 255

    low = percentile(0.02)
    high = percentile(0.98)

    if high <= low:
        low, high = 0, 255

    rows = []
    ramp_max = len(ASCII_RAMP) - 1

    for pixel_row in pixels:
        chars = []
        for luminance in pixel_row:
            adjusted = max(0.0, min(1.0, (luminance - low) / (high - low)))
            ramp_index = round(adjusted * ramp_max)
            chars.append(ASCII_RAMP[ramp_index])
        rows.append("".join(chars))

    return "\n".join(rows)



def render_half_block_frame(
    frame: bytes,
    width: int,
    height: int,
) -> str:
    """Render two pixels per terminal cell in green phosphor style."""
    if width <= 0 or height <= 0 or height % 2:
        raise ValueError("Dimensions must be positive and height must be even.")
    if len(frame) != width * height:
        raise ValueError("Frame buffer size does not match its dimensions.")

    def phosphor(value: int) -> tuple[int, int, int]:
        intensity = round((value / 255) ** 0.88 * 255)
        return 0, intensity, round(intensity * 0.18)

    rows = []
    for y in range(0, height, 2):
        chars = []
        for x in range(width):
            top = frame[y * width + x]
            bottom = frame[(y + 1) * width + x]

            _, fg_green, fg_blue = phosphor(top)
            _, bg_green, bg_blue = phosphor(bottom)

            chars.append(
                f"\x1b[38;2;0;{fg_green};{fg_blue};"
                f"48;2;0;{bg_green};{bg_blue}m▀"
            )

        rows.append("".join(chars) + "\x1b[0m")

    return "\n".join(rows)



HYBRID_RAMP = "  .,:;!|/\\-+=*x#%&$@"


def render_hybrid_frame(frame: bytes, width: int, height: int) -> str:
    """Render one green phosphor ASCII character per grayscale pixel."""
    if width <= 0 or height <= 0:
        raise ValueError("Dimensions must be positive.")
    if len(frame) != width * height:
        raise ValueError("Frame buffer size does not match its dimensions.")

    ramp_max = len(HYBRID_RAMP) - 1
    rows = []

    for y in range(height):
        chars = []
        for x in range(width):
            value = frame[y * width + x]
            ramp_index = round(value * ramp_max / 255)
            char = HYBRID_RAMP[ramp_index]

            intensity = 150 + round((value / 255) * 105)

            chars.append(
                f"\x1b[38;2;{intensity};{intensity};{intensity}m{char}"
            )

        rows.append("".join(chars) + "\x1b[0m")

    return "\n".join(rows)
