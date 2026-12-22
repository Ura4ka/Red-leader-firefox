from pathlib import Path
from PIL import Image

SRC = Path("assets/icon.png")
APP = Path("firefox/mobile/android/fenix/app/src")

RES_DIRS = [
    APP / "main/res",
    APP / "fenix/res",
    APP / "debug/res",
    APP / "fenixDebug/res",
    APP / "nightly/res",
    APP / "beta/res",
    APP / "release/res",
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
ANDROID_NS = "http://schemas.android.com/apk/res/android"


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

TARGET_STEMS = ("ic_launcher", "ic_launcher_round", "ic_launcher_foreground")

for res in RES_DIRS:
    if not res.parent.exists():
        continue

    print(f"Applying icon to: {res}")

    for pattern in ("mipmap-*/*", "drawable*/*"):
        for old in res.glob(pattern):
            if old.is_file() and old.stem in TARGET_STEMS:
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
    fg.save(fg_dir / "ic_launcher_foreground.png")

    anydpi = res / "mipmap-anydpi-v26"
    anydpi.mkdir(parents=True, exist_ok=True)
    xml = f"""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="{ANDROID_NS}">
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
