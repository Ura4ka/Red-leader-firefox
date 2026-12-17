from pathlib import Path
from PIL import Image

SRC = Path("assets/icon.png")
APP = Path("firefox/mobile/android/fenix/app/src")

RES_DIRS = [
    APP / "main/res",
    APP / "debug/res",
    APP / "fenixDebug/res",
]

SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

BG_HEX = "#160B06"
WHITE_THRESHOLD = 240


def strip_white_bg(im: Image.Image, threshold: int = WHITE_THRESHOLD) -> Image.Image:
    im = im.convert("RGBA")
    pixels = im.getdata()
    cleaned = [
        (r, g, b, 0) if (a > 0 and r >= threshold and g >= threshold and b >= threshold) else (r, g, b, a)
        for r, g, b, a in pixels
    ]
    im.putdata(cleaned)
    return im


def make_square(im: Image.Image, size: int, fill_ratio: float, bg: str | None = None) -> Image.Image:
    im = im.convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    target = int(size * fill_ratio)
    im.thumbnail((target, target), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), bg if bg else (0, 0, 0, 0))
    canvas.paste(im, ((size - im.width) // 2, (size - im.height) // 2), im)
    return canvas


if not SRC.exists():
    raise SystemExit(f"Не найден файл иконки: {SRC}")

raw = strip_white_bg(Image.open(SRC))

for res in RES_DIRS:
    # Полная очистка старых иконок (.webp, .png, .xml), чтобы избежать дубликатов при сборке
    for old in res.glob("mipmap-*/ic_launcher*"):
        if old.is_file():
            old.unlink()
    for old in res.glob("drawable*/ic_launcher*"):
        if old.is_file():
            old.unlink()

    for folder, px in SIZES.items():
        out_dir = res / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        icon = make_square(raw, px, fill_ratio=0.82, bg=BG_HEX)
        icon.save(out_dir / "ic_launcher.png")
        icon.save(out_dir / "ic_launcher_round.png")

    fg_dir = res / "drawable-nodpi"
    fg_dir.mkdir(parents=True, exist_ok=True)
    fg = make_square(raw, 432, fill_ratio=0.64, bg=None)
    fg.save(fg_dir / "ic_launcher_foreground_custom.png")

    anydpi = res / "mipmap-anydpi-v26"
    anydpi.mkdir(parents=True, exist_ok=True)
    xml = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://android.com">
    <background android:drawable="@color/ic_launcher_bg_custom"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground_custom"/>
</adaptive-icon>
"""
    (anydpi / "ic_launcher.xml").write_text(xml, encoding="utf-8")
    (anydpi / "ic_launcher_round.xml").write_text(xml, encoding="utf-8")

    values = res / "values"
    values.mkdir(parents=True, exist_ok=True)
    (values / "ic_launcher_bg_custom.xml").write_text(
        f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        f'    <color name="ic_launcher_bg_custom">{BG_HEX}</color>\n</resources>\n',
        encoding="utf-8",
    )

print("Custom launcher icon applied cleanly.")
