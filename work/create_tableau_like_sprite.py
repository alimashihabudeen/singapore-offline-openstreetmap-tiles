from __future__ import annotations

import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


BASE = Path(os.environ.get("SG_OSM_TILES_DIR", Path.home() / "sg-osm-tiles"))
BASE_DIR = BASE / "styles" / "sg-tableau"
HYBRID_DIR = BASE / "styles" / "sg-tableau-world-lowzoom"

COLORS = {
    "airport": "#4d5fa8",
    "mrt": "#254aa5",
    "park": "#2f8f46",
    "hospital": "#d64545",
    "school": "#8a6a20",
    "college": "#7057a6",
    "restaurant": "#9a6a32",
    "bus": "#2f6fb3",
    "shop": "#6e7f35",
    "landmark": "#9a6a32",
    "museum": "#7b6aa8",
    "hotel": "#7a6a5a",
    "worship": "#7a6a5a",
    "civic": "#7a6a5a",
    "parking": "#3f6fa8",
    "ferry": "#327fa8",
    "golf": "#2f8f46",
    "fuel": "#7a6a5a",
    "pharmacy": "#4f9b6a",
    "bank": "#7a6a5a",
    "toilet": "#6f7780",
    "police": "#3f6fa8",
    "fire": "#d45f45",
    "post": "#9a6a32",
    "library": "#7b6aa8",
    "cinema": "#7a6a5a",
    "sports": "#2f8f46",
    "playground": "#2f8f46",
    "info": "#3f6fa8",
    "taxi": "#9a8a20",
    "bicycle": "#327fa8",
}


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def base_icon(scale: int, color: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    size = 32 * scale
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse(
        [3 * scale, 3 * scale, 29 * scale, 29 * scale],
        fill="#ffffff",
        outline=color,
        width=2 * scale,
    )
    return img, d


def flat_icon(scale: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    size = 32 * scale
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def letter_icon(scale: int, color: str, label: str) -> Image.Image:
    img, d = base_icon(scale, color)
    d.ellipse([7 * scale, 7 * scale, 25 * scale, 25 * scale], fill=color)
    f = font(14 * scale, bold=True)
    bbox = d.textbbox((0, 0), label, font=f)
    x = (32 * scale - (bbox[2] - bbox[0])) / 2
    y = (32 * scale - (bbox[3] - bbox[1])) / 2 - 1 * scale
    d.text((x, y), label, fill="#ffffff", font=f)
    return img


def hospital(scale: int) -> Image.Image:
    color = COLORS["hospital"]
    img, d = flat_icon(scale)
    s = scale
    d.rounded_rectangle([14 * s, 7 * s, 18 * s, 25 * s], radius=1 * s, fill=color)
    d.rounded_rectangle([7 * s, 14 * s, 25 * s, 18 * s], radius=1 * s, fill=color)
    return img


def airport(scale: int) -> Image.Image:
    color = COLORS["airport"]
    img, d = base_icon(scale, color)
    s = scale
    plane = [
        (16 * s, 5 * s),
        (19 * s, 15 * s),
        (28 * s, 18 * s),
        (28 * s, 21 * s),
        (19 * s, 20 * s),
        (17 * s, 27 * s),
        (15 * s, 27 * s),
        (13 * s, 20 * s),
        (4 * s, 21 * s),
        (4 * s, 18 * s),
        (13 * s, 15 * s),
    ]
    d.polygon(plane, fill=color)
    return img


def mrt(scale: int) -> Image.Image:
    color = COLORS["mrt"]
    size = 32 * scale
    s = scale
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([3 * s, 3 * s, 29 * s, 29 * s], radius=6 * s, fill="#ffffff", outline=color, width=2 * s)
    d.rounded_rectangle([8 * s, 7 * s, 24 * s, 22 * s], radius=3 * s, fill=color)
    d.rectangle([11 * s, 10 * s, 15 * s, 15 * s], fill="#ffffff")
    d.rectangle([17 * s, 10 * s, 21 * s, 15 * s], fill="#ffffff")
    d.ellipse([11 * s, 17 * s, 14 * s, 20 * s], fill="#ffffff")
    d.ellipse([18 * s, 17 * s, 21 * s, 20 * s], fill="#ffffff")
    d.line([11 * s, 25 * s, 8 * s, 28 * s], fill=color, width=2 * s)
    d.line([21 * s, 25 * s, 24 * s, 28 * s], fill=color, width=2 * s)
    return img


def park(scale: int) -> Image.Image:
    color = COLORS["park"]
    img, d = flat_icon(scale)
    s = scale
    d.rectangle([15 * s, 15 * s, 18 * s, 25 * s], fill="#8a6a3a")
    d.ellipse([8 * s, 9 * s, 17 * s, 18 * s], fill=color)
    d.ellipse([15 * s, 9 * s, 24 * s, 18 * s], fill=color)
    d.ellipse([11 * s, 5 * s, 21 * s, 16 * s], fill="#4a9d58")
    d.rectangle([10 * s, 24 * s, 23 * s, 26 * s], fill=color)
    return img


def school(scale: int) -> Image.Image:
    color = COLORS["school"]
    img, d = flat_icon(scale)
    s = scale
    d.rectangle([8 * s, 13 * s, 24 * s, 25 * s], fill=color)
    d.polygon([(6 * s, 13 * s), (16 * s, 6 * s), (26 * s, 13 * s)], fill=color)
    d.rectangle([10 * s, 16 * s, 13 * s, 19 * s], fill="#f7f3e8")
    d.rectangle([15 * s, 16 * s, 18 * s, 19 * s], fill="#f7f3e8")
    d.rectangle([20 * s, 16 * s, 23 * s, 19 * s], fill="#f7f3e8")
    d.rectangle([14 * s, 20 * s, 18 * s, 25 * s], fill="#f7f3e8")
    return img


def college(scale: int) -> Image.Image:
    color = COLORS["college"]
    img, d = flat_icon(scale)
    s = scale
    d.polygon([(16 * s, 7 * s), (6 * s, 12 * s), (16 * s, 17 * s), (26 * s, 12 * s)], fill=color)
    d.polygon([(11 * s, 17 * s), (16 * s, 20 * s), (21 * s, 17 * s), (21 * s, 22 * s), (11 * s, 22 * s)], fill=color)
    d.line([24 * s, 13 * s, 24 * s, 20 * s], fill=color, width=2 * s)
    d.ellipse([23 * s, 20 * s, 25 * s, 22 * s], fill=color)
    return img


def shop(scale: int) -> Image.Image:
    color = COLORS["shop"]
    img, d = flat_icon(scale)
    s = scale
    d.rectangle([8 * s, 13 * s, 24 * s, 24 * s], fill=color)
    d.polygon([(8 * s, 13 * s), (11 * s, 7 * s), (21 * s, 7 * s), (24 * s, 13 * s)], fill=color)
    d.rectangle([11 * s, 16 * s, 15 * s, 20 * s], fill="#ffffff")
    d.rectangle([17 * s, 16 * s, 21 * s, 24 * s], fill="#ffffff")
    return img


def landmark(scale: int) -> Image.Image:
    color = COLORS["landmark"]
    img, d = flat_icon(scale)
    s = scale
    d.ellipse([12 * s, 12 * s, 20 * s, 20 * s], fill=color)
    d.ellipse([14 * s, 14 * s, 18 * s, 18 * s], fill="#f7f3e8")
    return img


def museum(scale: int) -> Image.Image:
    color = COLORS["museum"]
    img, d = flat_icon(scale)
    s = scale
    d.polygon([(16 * s, 6 * s), (6 * s, 11 * s), (26 * s, 11 * s)], fill=color)
    d.rectangle([7 * s, 12 * s, 25 * s, 15 * s], fill=color)
    for x in [9, 14, 19, 24]:
        d.rectangle([x * s, 15 * s, (x + 2) * s, 24 * s], fill=color)
    d.rectangle([6 * s, 24 * s, 26 * s, 27 * s], fill=color)
    return img


def hotel(scale: int) -> Image.Image:
    color = COLORS["hotel"]
    img, d = flat_icon(scale)
    s = scale
    d.rectangle([6 * s, 15 * s, 26 * s, 23 * s], fill=color)
    d.rectangle([6 * s, 11 * s, 10 * s, 23 * s], fill=color)
    d.rectangle([11 * s, 12 * s, 24 * s, 16 * s], fill=color)
    d.rectangle([13 * s, 13 * s, 21 * s, 15 * s], fill="#f7f3e8")
    d.rectangle([6 * s, 23 * s, 26 * s, 25 * s], fill=color)
    return img


def worship(scale: int) -> Image.Image:
    color = COLORS["worship"]
    img, d = flat_icon(scale)
    s = scale
    d.rectangle([14 * s, 6 * s, 18 * s, 25 * s], fill=color)
    d.rectangle([8 * s, 12 * s, 24 * s, 16 * s], fill=color)
    return img


def civic(scale: int) -> Image.Image:
    color = COLORS["civic"]
    img, d = flat_icon(scale)
    s = scale
    d.polygon([(16 * s, 6 * s), (6 * s, 12 * s), (26 * s, 12 * s)], fill=color)
    d.rectangle([8 * s, 13 * s, 24 * s, 16 * s], fill=color)
    for x in [9, 14, 19]:
        d.rectangle([x * s, 16 * s, (x + 2) * s, 25 * s], fill=color)
    d.rectangle([7 * s, 25 * s, 25 * s, 27 * s], fill=color)
    return img


def parking(scale: int) -> Image.Image:
    color = COLORS["parking"]
    img, d = flat_icon(scale)
    s = scale
    d.rounded_rectangle([8 * s, 5 * s, 24 * s, 27 * s], radius=3 * s, fill=color)
    f = font(17 * scale, bold=True)
    bbox = d.textbbox((0, 0), "P", font=f)
    d.text(((32 * s - (bbox[2] - bbox[0])) / 2, 7 * s), "P", fill="#ffffff", font=f)
    return img


def ferry(scale: int) -> Image.Image:
    color = COLORS["ferry"]
    img, d = flat_icon(scale)
    s = scale
    d.polygon([(6 * s, 18 * s), (26 * s, 18 * s), (22 * s, 24 * s), (10 * s, 24 * s)], fill=color)
    d.rectangle([10 * s, 11 * s, 22 * s, 18 * s], fill=color)
    d.rectangle([12 * s, 13 * s, 15 * s, 16 * s], fill="#f7f3e8")
    d.rectangle([17 * s, 13 * s, 20 * s, 16 * s], fill="#f7f3e8")
    d.arc([6 * s, 21 * s, 15 * s, 29 * s], 180, 350, fill=color, width=2 * s)
    d.arc([17 * s, 21 * s, 26 * s, 29 * s], 190, 360, fill=color, width=2 * s)
    return img


def golf(scale: int) -> Image.Image:
    color = COLORS["golf"]
    img, d = flat_icon(scale)
    s = scale
    d.line([12 * s, 7 * s, 12 * s, 25 * s], fill=color, width=2 * s)
    d.polygon([(13 * s, 7 * s), (25 * s, 10 * s), (13 * s, 14 * s)], fill=color)
    d.ellipse([8 * s, 24 * s, 24 * s, 27 * s], outline=color, width=2 * s)
    d.ellipse([20 * s, 21 * s, 23 * s, 24 * s], fill=color)
    return img


def fuel(scale: int) -> Image.Image:
    color = COLORS["fuel"]; img, d = flat_icon(scale); s = scale
    d.rounded_rectangle([9*s, 6*s, 20*s, 26*s], radius=2*s, fill=color)
    d.rectangle([11*s, 9*s, 18*s, 14*s], fill="#f7f3e8")
    d.line([20*s, 10*s, 25*s, 14*s, 25*s, 23*s], fill=color, width=2*s)
    d.rectangle([8*s, 25*s, 21*s, 27*s], fill=color)
    return img


def pharmacy(scale: int) -> Image.Image:
    color = COLORS["pharmacy"]; img, d = flat_icon(scale); s = scale
    d.rounded_rectangle([8*s, 8*s, 24*s, 24*s], radius=2*s, fill=color)
    d.rectangle([14*s, 10*s, 18*s, 22*s], fill="#f7f3e8")
    d.rectangle([10*s, 14*s, 22*s, 18*s], fill="#f7f3e8")
    return img


def bank(scale: int) -> Image.Image:
    color = COLORS["bank"]; img, d = flat_icon(scale); s = scale
    d.polygon([(16*s, 6*s), (6*s, 12*s), (26*s, 12*s)], fill=color)
    for x in [8, 13, 18, 23]:
        d.rectangle([x*s, 13*s, (x+2)*s, 24*s], fill=color)
    d.rectangle([6*s, 24*s, 26*s, 27*s], fill=color)
    return img


def toilet(scale: int) -> Image.Image:
    color = COLORS["toilet"]; img, d = flat_icon(scale); s = scale
    d.ellipse([8*s, 6*s, 12*s, 10*s], fill=color)
    d.rectangle([8*s, 11*s, 12*s, 24*s], fill=color)
    d.ellipse([20*s, 6*s, 24*s, 10*s], fill=color)
    d.polygon([(20*s, 11*s), (25*s, 24*s), (15*s, 24*s)], fill=color)
    return img


def police(scale: int) -> Image.Image:
    color = COLORS["police"]; img, d = flat_icon(scale); s = scale
    d.polygon([(16*s, 5*s), (24*s, 8*s), (22*s, 23*s), (16*s, 27*s), (10*s, 23*s), (8*s, 8*s)], fill=color)
    d.polygon([(16*s, 9*s), (18*s, 14*s), (23*s, 14*s), (19*s, 17*s), (21*s, 22*s), (16*s, 19*s), (11*s, 22*s), (13*s, 17*s), (9*s, 14*s), (14*s, 14*s)], fill="#f7f3e8")
    return img


def fire(scale: int) -> Image.Image:
    color = COLORS["fire"]; img, d = flat_icon(scale); s = scale
    d.polygon([(16*s, 5*s), (22*s, 14*s), (20*s, 24*s), (16*s, 27*s), (12*s, 24*s), (10*s, 16*s), (13*s, 12*s)], fill=color)
    d.polygon([(16*s, 13*s), (19*s, 19*s), (16*s, 24*s), (13*s, 19*s)], fill="#f7c66a")
    return img


def post(scale: int) -> Image.Image:
    color = COLORS["post"]; img, d = flat_icon(scale); s = scale
    d.rectangle([6*s, 10*s, 26*s, 23*s], fill=color)
    d.polygon([(6*s, 10*s), (16*s, 17*s), (26*s, 10*s)], fill="#f7f3e8")
    d.line([6*s, 23*s, 13*s, 16*s], fill="#f7f3e8", width=1*s)
    d.line([26*s, 23*s, 19*s, 16*s], fill="#f7f3e8", width=1*s)
    return img


def library(scale: int) -> Image.Image:
    color = COLORS["library"]; img, d = flat_icon(scale); s = scale
    d.rectangle([7*s, 8*s, 14*s, 25*s], fill=color)
    d.rectangle([15*s, 8*s, 22*s, 25*s], fill=color)
    d.rectangle([23*s, 10*s, 26*s, 25*s], fill=color)
    for x in [9, 17]:
        d.line([x*s, 12*s, (x+3)*s, 12*s], fill="#f7f3e8", width=1*s)
    return img


def cinema(scale: int) -> Image.Image:
    color = COLORS["cinema"]; img, d = flat_icon(scale); s = scale
    d.rounded_rectangle([6*s, 9*s, 26*s, 23*s], radius=2*s, fill=color)
    for x in [9, 15, 21]:
        d.rectangle([x*s, 7*s, (x+3)*s, 10*s], fill=color)
    d.polygon([(14*s, 13*s), (14*s, 20*s), (21*s, 16*s)], fill="#f7f3e8")
    return img


def sports(scale: int) -> Image.Image:
    color = COLORS["sports"]; img, d = flat_icon(scale); s = scale
    d.rounded_rectangle([6*s, 8*s, 26*s, 24*s], radius=2*s, outline=color, width=2*s)
    d.line([16*s, 8*s, 16*s, 24*s], fill=color, width=1*s)
    d.line([6*s, 16*s, 26*s, 16*s], fill=color, width=1*s)
    d.ellipse([13*s, 13*s, 19*s, 19*s], outline=color, width=1*s)
    return img


def playground(scale: int) -> Image.Image:
    color = COLORS["playground"]; img, d = flat_icon(scale); s = scale
    d.line([8*s, 25*s, 14*s, 8*s, 20*s, 25*s], fill=color, width=2*s)
    d.line([14*s, 8*s, 24*s, 8*s, 27*s, 25*s], fill=color, width=2*s)
    d.arc([16*s, 11*s, 26*s, 25*s], 270, 90, fill=color, width=2*s)
    return img


def info(scale: int) -> Image.Image:
    color = COLORS["info"]; img, d = flat_icon(scale); s = scale
    f = font(22*s, bold=True)
    d.text((13*s, 4*s), "i", fill=color, font=f)
    return img


def taxi(scale: int) -> Image.Image:
    color = COLORS["taxi"]; img, d = flat_icon(scale); s = scale
    d.rounded_rectangle([6*s, 12*s, 26*s, 22*s], radius=2*s, fill=color)
    d.polygon([(10*s, 12*s), (13*s, 8*s), (20*s, 8*s), (23*s, 12*s)], fill=color)
    d.rectangle([14*s, 6*s, 18*s, 8*s], fill=color)
    d.ellipse([9*s, 20*s, 13*s, 24*s], fill=color)
    d.ellipse([19*s, 20*s, 23*s, 24*s], fill=color)
    return img


def bicycle(scale: int) -> Image.Image:
    color = COLORS["bicycle"]; img, d = flat_icon(scale); s = scale
    d.ellipse([6*s, 17*s, 14*s, 25*s], outline=color, width=2*s)
    d.ellipse([20*s, 17*s, 28*s, 25*s], outline=color, width=2*s)
    d.line([10*s, 21*s, 15*s, 13*s, 21*s, 21*s, 15*s, 21*s, 10*s, 21*s], fill=color, width=2*s)
    d.line([15*s, 13*s, 19*s, 13*s], fill=color, width=2*s)
    return img


def restaurant(scale: int) -> Image.Image:
    color = COLORS["restaurant"]
    img, d = flat_icon(scale)
    s = scale
    d.rounded_rectangle([9 * s, 8 * s, 11 * s, 24 * s], radius=1 * s, fill=color)
    d.line([8 * s, 8 * s, 8 * s, 14 * s], fill=color, width=1 * s)
    d.line([10 * s, 8 * s, 10 * s, 14 * s], fill=color, width=1 * s)
    d.line([12 * s, 8 * s, 12 * s, 14 * s], fill=color, width=1 * s)
    d.rounded_rectangle([19 * s, 8 * s, 22 * s, 24 * s], radius=1 * s, fill=color)
    return img


def bus(scale: int) -> Image.Image:
    color = COLORS["bus"]
    img, d = flat_icon(scale)
    s = scale
    d.rounded_rectangle([5 * s, 10 * s, 27 * s, 21 * s], radius=2 * s, fill=color)
    d.rectangle([8 * s, 12 * s, 13 * s, 16 * s], fill="#ffffff")
    d.rectangle([15 * s, 12 * s, 20 * s, 16 * s], fill="#ffffff")
    d.rectangle([22 * s, 12 * s, 25 * s, 16 * s], fill="#ffffff")
    d.rectangle([6 * s, 17 * s, 9 * s, 20 * s], fill="#ffffff")
    d.ellipse([8 * s, 19 * s, 12 * s, 23 * s], fill="#ffffff")
    d.ellipse([20 * s, 19 * s, 24 * s, 23 * s], fill="#ffffff")
    d.ellipse([9 * s, 20 * s, 11 * s, 22 * s], fill=color)
    d.ellipse([21 * s, 20 * s, 23 * s, 22 * s], fill=color)
    return img


DRAWERS = {
    "mrt": mrt,
    "airport": airport,
    "hospital": hospital,
    "park": park,
    "school": school,
    "college": college,
    "restaurant": restaurant,
    "bus": bus,
    "shop": shop,
    "landmark": landmark,
    "museum": museum,
    "hotel": hotel,
    "worship": worship,
    "civic": civic,
    "parking": parking,
    "ferry": ferry,
    "golf": golf,
    "fuel": fuel,
    "pharmacy": pharmacy,
    "bank": bank,
    "toilet": toilet,
    "police": police,
    "fire": fire,
    "post": post,
    "library": library,
    "cinema": cinema,
    "sports": sports,
    "playground": playground,
    "info": info,
    "taxi": taxi,
    "bicycle": bicycle,
}


def make_sprite(scale: int) -> None:
    icon_size = 32 * scale
    padding = 4 * scale
    names = list(DRAWERS)
    width = len(names) * icon_size + (len(names) - 1) * padding
    sprite = Image.new("RGBA", (width, icon_size), (0, 0, 0, 0))
    meta = {}
    x = 0
    for name in names:
        icon = DRAWERS[name](scale)
        sprite.paste(icon, (x, 0), icon)
        meta[name] = {"width": icon_size, "height": icon_size, "x": x, "y": 0, "pixelRatio": scale}
        x += icon_size + padding

    suffix = "@2x" if scale == 2 else ""
    for out_dir in [BASE_DIR, HYBRID_DIR]:
        out_dir.mkdir(parents=True, exist_ok=True)
        sprite.save(out_dir / f"sprite{suffix}.png")
        (out_dir / f"sprite{suffix}.json").write_text(json.dumps(meta, indent=2) + "\n")


def main() -> None:
    make_sprite(1)
    make_sprite(2)
    print(f"Wrote sprites to {BASE_DIR} and {HYBRID_DIR}")


if __name__ == "__main__":
    main()
