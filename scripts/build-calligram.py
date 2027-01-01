"""Render a type-built portrait from the user's headshot for the GitHub README."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCE = ASSETS / "headshot-source.png"
WORDS = (
    "ADEBAYO ANUOLUWA SUCCESS  TABS  SOLGUARD  COWRIE  "
    "BUILDING SOFTWARE  TYPESCRIPT  RUST  PYTHON  SOLANA  "
    "PRIVATE BY DESIGN  FULL STACK  "
)


def make_portrait() -> Image.Image:
    source = Image.open(SOURCE).convert("RGB")
    if source.size != (460, 460):
        raise ValueError("Expected the 460x460 headshot used for the portrait")

    source_mask = Image.new("L", source.size)
    ImageDraw.Draw(source_mask).polygon(
        [
            (91, 460), (88, 426), (110, 390), (145, 370), (162, 345),
            (139, 306), (128, 266), (120, 226), (127, 183), (133, 137),
            (150, 100), (188, 78), (247, 71), (296, 85), (330, 110),
            (342, 151), (336, 206), (326, 262), (313, 315), (327, 350),
            (376, 369), (429, 398), (460, 430), (460, 460),
        ],
        fill=255,
    )

    canvas = Image.new("RGBA", (1000, 1000))
    scale, offset_x, offset_y = 2.45, -120, -120
    size = round(460 * scale)
    photo = source.resize((size, size), Image.Resampling.LANCZOS)
    mask = source_mask.resize((size, size), Image.Resampling.LANCZOS)
    canvas_mask = Image.new("L", canvas.size)
    canvas_mask.paste(mask, (offset_x, offset_y))
    silhouette = Image.new("RGBA", canvas.size, "#071321")
    silhouette.putalpha(canvas_mask)
    canvas.alpha_composite(silhouette)
    ghost = Image.new("RGBA", canvas.size)
    ghost.paste(photo, (offset_x, offset_y))
    ghost.putalpha(canvas_mask.point(lambda value: round(value * 0.62)))
    canvas.alpha_composite(ghost)

    font_candidates = [
        Path("C:/Windows/Fonts/consola.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        Path("/System/Library/Fonts/Menlo.ttc"),
    ]
    font_path = next((path for path in font_candidates if path.exists()), None)
    if font_path is None:
        raise FileNotFoundError("A monospace font is needed to render the portrait")
    glyph_font = ImageFont.truetype(str(font_path), 15)
    draw = ImageDraw.Draw(canvas)
    tones = ImageOps.autocontrast(ImageEnhance.Contrast(source).enhance(1.15))
    text = WORDS * 120
    index = 0

    for y in range(0, 1000, 14):
        for x in range(0, 1000, 10):
            char = text[index % len(text)]
            index += 1
            src_x = round((x + 5 - offset_x) / scale)
            src_y = round((y + 7 - offset_y) / scale)
            if not (0 <= src_x < 460 and 0 <= src_y < 460):
                continue
            if source_mask.getpixel((src_x, src_y)) == 0 or char == " ":
                continue
            red, green, blue = tones.getpixel((src_x, src_y))
            color = (
                min(255, round(red * 0.86 + 42)),
                min(255, round(green * 0.88 + 56)),
                min(255, round(blue * 0.98 + 70)),
                255,
            )
            draw.text((x, y), char, font=glyph_font, fill=color)

    canvas.save(ASSETS / "portrait-calligram.png", optimize=True)
    return canvas


if __name__ == "__main__":
    make_portrait()
