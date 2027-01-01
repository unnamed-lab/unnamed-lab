"""Rebuild the GitHub profile portrait from the public headshot in assets/."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCE = ASSETS / "headshot-source.png"
WORDS = (
    "ADEBAYO ANUOLUWA SUCCESS  UNNAMED LAB  TABS  SOLGUARD  COWRIE  "
    "TYPESCRIPT  RUST  PYTHON  SOLANA  BUILD SYSTEMS  PRIVATE MONEY  "
    "FULL STACK  EXPLAINABLE SOFTWARE  "
)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = {
        "mono": [
            Path("C:/Windows/Fonts/consola.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
            Path("/System/Library/Fonts/Menlo.ttc"),
        ],
        "display": [
            Path("C:/Windows/Fonts/segoeuib.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        ],
    }
    for path in candidates[name]:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    raise FileNotFoundError(f"No suitable {name} font found")


def make_portrait() -> Image.Image:
    source = Image.open(SOURCE).convert("RGB")
    if source.size != (460, 460):
        raise ValueError("Expected the 460x460 GitHub avatar used for the portrait mask")

    mask = Image.new("L", source.size)
    ImageDraw.Draw(mask).polygon(
        [
            (91, 460), (88, 426), (110, 390), (145, 370), (162, 345),
            (139, 306), (128, 266), (120, 226), (127, 183), (133, 137),
            (150, 100), (188, 78), (247, 71), (296, 85), (330, 110),
            (342, 151), (336, 206), (326, 262), (313, 315), (327, 350),
            (376, 369), (429, 398), (460, 430), (460, 460),
        ],
        fill=255,
    )

    scale = 2
    portrait = Image.new("RGBA", (920, 920), (0, 0, 0, 0))
    ghost = source.resize((920, 920), Image.Resampling.LANCZOS).convert("RGBA")
    ghost.putalpha(mask.resize((920, 920), Image.Resampling.NEAREST).point(lambda value: 88 if value else 0))
    portrait.alpha_composite(ghost)
    draw = ImageDraw.Draw(portrait)
    face_font = font("mono", 11)
    tones = ImageOps.autocontrast(ImageEnhance.Contrast(source.convert("L")).enhance(1.35))
    text = WORDS * 90
    index = 0

    for y in range(0, 920, 10):
        x = 0
        while x < 920:
            char = text[index]
            index += 1
            advance = draw.textlength(char, font=face_font)
            sample_x = min(459, max(0, round((x + advance / 2) / scale)))
            sample_y = min(459, max(0, round((y + 5) / scale)))
            if mask.getpixel((sample_x, sample_y)):
                luminance = tones.getpixel((sample_x, sample_y))
                amount = min(1.0, max(0.0, luminance / 225))
                color = (
                    int(54 + 191 * amount),
                    int(91 + 143 * amount),
                    int(137 + 92 * amount),
                    255,
                )
                draw.text((x, y), char, font=face_font, fill=color)
            x += max(advance, 4)

    # A few traced highlights preserve the glasses and expression at README size.
    def trace(points: list[tuple[int, int]], color: str, width: int = 3) -> None:
        draw.line([(x * scale, y * scale) for x, y in points], fill=color, width=width, joint="curve")

    trace([(152, 218), (165, 219), (172, 223), (216, 227), (227, 234)], "#c4c9ab")
    trace([(227, 234), (239, 230), (285, 230), (301, 233)], "#c4c9ab")
    trace([(165, 222), (165, 246), (174, 262), (193, 271), (212, 267), (224, 253)], "#93a9af", 2)
    trace([(237, 236), (239, 255), (255, 267), (278, 269), (293, 253)], "#93a9af", 2)
    trace([(214, 324), (232, 331), (251, 330), (268, 322)], "#9baeb3", 2)

    preview = Image.new("RGBA", portrait.size, "#0b1626")
    preview.alpha_composite(portrait)
    preview.convert("RGB").save(ASSETS / "portrait-calligram.png", optimize=True)
    return portrait


def make_hero(portrait: Image.Image) -> None:
    hero = Image.new("RGB", (1200, 460), "#0b1626")
    draw = ImageDraw.Draw(hero)
    mono = font("mono", 17)
    display = font("display", 63)
    label = font("mono", 20)

    draw.rectangle((24, 24, 1175, 435), outline="#30465f", width=2)
    draw.line((52, 95, 662, 95), fill="#30465f", width=2)
    draw.text((52, 56), "UNNAMED / LAB", font=mono, fill="#81d8e5")
    draw.text((52, 129), "Adebayo", font=display, fill="#eef3f6")
    draw.text((52, 208), "Anuoluwa Success", font=display, fill="#eef3f6")
    draw.text((55, 318), "Products  /  infrastructure  /  privacy", font=label, fill="#a9c1d5")
    draw.line((55, 380, 663, 380), fill="#30465f", width=2)
    draw.ellipse((55, 397, 65, 407), fill="#81d8e5")
    draw.text((78, 391), "FULL-STACK DEVELOPER · NIGERIA", font=mono, fill="#a9c1d5")

    figure = portrait.resize((460, 460), Image.Resampling.LANCZOS)
    hero.paste(figure, (710, 0), figure)
    hero.save(ASSETS / "profile-hero.png", optimize=True)


if __name__ == "__main__":
    make_hero(make_portrait())
