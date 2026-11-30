"""YouTube 16:9 thumbnail compositor (Pillow) for Blender 3D renders.

Overlays bold NotoSans-Black typography, glowing callout pills, and subtle studio glow
onto a clean 3D render without needing to re-render Blender for each language.

Usage:
  uv run python assets/blender/compose_thumbnail.py \
      --bg videos/video_genetic_shooter/thumbnail_3d.png \
      --lang ru \
      --out videos/video_genetic_shooter/thumbnail_ru.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_BLACK = "/usr/share/fonts/noto/NotoSans-Black.ttf"
FONT_BOLD = "/usr/share/fonts/noto/NotoSans-Bold.ttf"
FONT_FALLBACK = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"

COPY: dict[str, dict[str, str]] = {
    "ru": {
        "eyebrow": "ИИ УЧИТСЯ С НУЛЯ",
        "headline_a": "1 vs ",
        "headline_b": "50 000",
        "headline_line2": "БРОСКОВ",
        "sub": "РОБОТ 42°  •  ЭВОЛЮЦИЯ 54°",
        "arc_opt": "54°  •  56% СВИШ",
        "arc_flat": "42°  •  14% СВИШ",
    },
    "en": {
        "eyebrow": "AI LEARNS FROM SCRATCH",
        "headline_a": "1 vs ",
        "headline_b": "50,000",
        "headline_line2": "SHOTS",
        "sub": "ROBOT 42°  •  EVOLVED 54°",
        "arc_opt": "54°  •  56% SWISH",
        "arc_flat": "42°  •  14% SWISH",
    },
    "uk": {
        "eyebrow": "ШІ ВЧИТЬСЯ З НУЛЯ",
        "headline_a": "1 vs ",
        "headline_b": "50 000",
        "headline_line2": "КИДКІВ",
        "sub": "РОБОТ 42°  •  ЕВОЛЮЦІЯ 54°",
        "arc_opt": "54°  •  56% СВІШ",
        "arc_flat": "42°  •  14% СВІШ",
    },
}


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    for candidate in (path, FONT_BOLD, FONT_FALLBACK):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()  # type: ignore[return-value]


def add_radial_glow(canvas: Image.Image, cx: int, cy: int, radius: int, color: tuple[int, int, int], alpha: int) -> None:
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*color, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=int(radius * 0.55)))
    canvas.alpha_composite(glow)


def draw_pill(
    canvas: Image.Image,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    *,
    fill: tuple[int, int, int, int],
    border: tuple[int, int, int, int],
    text_color: tuple[int, int, int, int],
    pad_x: int = 28,
    pad_y: int = 14,
    radius: int = 22,
    border_width: int = 3,
) -> tuple[int, int, int, int]:
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rect = (x, y, x + tw + 2 * pad_x, y + th + 2 * pad_y)
    draw.rounded_rectangle(rect, radius=radius, fill=fill, outline=border, width=border_width)
    tx = x + pad_x - bbox[0]
    ty = y + pad_y - bbox[1]
    draw.text((tx, ty), text, font=font, fill=text_color)
    canvas.alpha_composite(overlay)
    return rect


def draw_shadow_text(
    canvas: Image.Image,
    pos: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    *,
    stroke_width: int = 4,
    stroke_fill: tuple[int, int, int, int] = (3, 6, 13, 240),
) -> tuple[int, int]:
    # Soft drop shadow layer
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.text((pos[0] + 6, pos[1] + 10), text, font=font, fill=(0, 0, 0, 210))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=12))
    canvas.alpha_composite(shadow)

    # Crisp foreground text
    fg = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(fg)
    fdraw.text(pos, text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    bbox = fdraw.textbbox(pos, text, font=font)
    canvas.alpha_composite(fg)
    return int(bbox[2] - bbox[0]), int(bbox[3] - bbox[1])


def compose_thumbnail(bg_path: Path, lang: str, out_path: Path) -> None:
    if lang not in COPY:
        raise ValueError(f"Unsupported lang {lang!r}; expected one of {sorted(COPY)}")
    c = COPY[lang]

    base = Image.open(bg_path).convert("RGBA")
    if base.size != (1920, 1080):
        base = base.resize((1920, 1080), Image.Resampling.LANCZOS)

    # Subtle cinematic glows behind ball & rim
    add_radial_glow(base, 1070, 230, 230, (245, 196, 81), 65)
    add_radial_glow(base, 1560, 560, 260, (56, 189, 248), 55)

    # Top-left eyebrow badge
    f_eyebrow = load_font(FONT_BLACK, 34)
    draw_pill(
        base,
        88,
        54,
        c["eyebrow"],
        f_eyebrow,
        fill=(15, 28, 48, 225),
        border=(56, 189, 248, 255),
        text_color=(125, 211, 252, 255),
        pad_x=28,
        pad_y=14,
        radius=20,
    )

    # Callout pill near golden evolved arc (54 deg) + thin leader line
    f_callout = load_font(FONT_BLACK, 36)
    opt_rect = draw_pill(
        base,
        1225,
        118,
        c["arc_opt"],
        f_callout,
        fill=(12, 36, 30, 230),
        border=(52, 211, 153, 255),
        text_color=(245, 196, 81, 255),
        pad_x=26,
        pad_y=14,
        radius=20,
    )
    # Callout pill below red flat arc (42 deg)
    flat_rect = draw_pill(
        base,
        740,
        435,
        c["arc_flat"],
        f_callout,
        fill=(44, 14, 24, 230),
        border=(251, 113, 133, 255),
        text_color=(253, 164, 175, 255),
        pad_x=26,
        pad_y=14,
        radius=20,
    )

    # Subtle connector dots/lines to the arcs
    line_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(line_layer)
    # Leader from opt pill left-mid to basketball/arc
    ldraw.line([(opt_rect[0], (opt_rect[1] + opt_rect[3]) // 2), (1120, 215)], fill=(245, 196, 81, 210), width=4)
    # Leader from flat pill top-mid up to red arc
    ldraw.line([((flat_rect[0] + flat_rect[2]) // 2, flat_rect[1]), (855, 365)], fill=(251, 113, 133, 210), width=4)
    base.alpha_composite(line_layer)

    # Giant YouTube headline in bottom-left negative space
    f_big = load_font(FONT_BLACK, 138)
    f_big2 = load_font(FONT_BLACK, 126)
    x0, y0 = 88, 608
    w_a, _ = draw_shadow_text(base, (x0, y0), c["headline_a"], f_big, (248, 250, 252, 255))
    draw_shadow_text(base, (x0 + w_a + 4, y0), c["headline_b"], f_big, (245, 196, 81, 255))
    draw_shadow_text(base, (x0, y0 + 148), c["headline_line2"], f_big2, (248, 250, 252, 255))

    # Bottom contrast bar pill
    f_sub = load_font(FONT_BOLD, 34)
    draw_pill(
        base,
        88,
        938,
        c["sub"],
        f_sub,
        fill=(15, 23, 42, 230),
        border=(245, 196, 81, 220),
        text_color=(241, 245, 249, 255),
        pad_x=28,
        pad_y=14,
        radius=18,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(out_path, format="PNG", optimize=True)
    print(f"Saved thumbnail ({lang}) -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Composite YouTube typography onto a 3D Blender thumbnail")
    parser.add_argument("--bg", required=True, help="Clean 3D render PNG path")
    parser.add_argument("--lang", choices=("ru", "en", "uk"), default="ru")
    parser.add_argument("--out", required=True, help="Output composited PNG path")
    args = parser.parse_args()
    compose_thumbnail(Path(args.bg), args.lang, Path(args.out))


if __name__ == "__main__":
    main()
