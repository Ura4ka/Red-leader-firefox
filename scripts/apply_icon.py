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
ANDROID_NS = "http://schemas.android.com/apk/res/android"


def make_full_square(im: Image.Image, size: int, fill_ratio: float = 1.0) -> Image.Image:
    im = im.convert("RGBA")
    # Обрезаем до квадрата по центру, если исходник прямоугольный
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    im = im.crop((left, top, left + side, top + side))

    target = int(size * fill_ratio)
    im = im.resize((target, target), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (size, size), BG_HEX)
    offset = (size - target) // 2
    canvas.paste(im, (offset, offset), im)
    return canvas


if not SRC.exists():
    raise SystemExit(f"Не найден файл иконки: {SRC}")

raw = Image.open(SRC)

TARGET_STEMS = (
    "ic_launcher",
    "ic_launcher_round",
    "ic_launcher_foreground",
    "ic_launcher_background",
)

for res in RES_DIRS:
    if not res.parent.exists():
        continue

    print(f"Applying icon with background to: {res}")

    for pattern in ("mipmap-*/*", "drawable*/*"):
        for old in res.glob(pattern):
            if old.is_file() and old.stem in TARGET_STEMS:
                old.unlink()

    # Растровые иконки заполняют 100% площади (без лишней рамки)
    for folder, px in SIZES.items():
        out_dir = res / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        icon = make_full_square(raw, px, fill_ratio=1.0)
        icon.save(out_dir / "ic_launcher.png")
        icon.save(out_dir / "ic_launcher_round.png")

    # Для адаптивной иконки foreground занимает ~72%, чтобы при обрезке лаунчером под круг/сквиркл не срезались края рисунка
    fg_dir = res / "drawable-nodpi"
    fg_dir.mkdir(parents=True, exist_ok=True)
    fg_adaptive = make_full_square(raw, 432, fill_ratio=0.72)
    fg_adaptive.save(fg_dir / "ic_launcher_foreground_custom.png")

    # Для экрана запуска (Splash Screen) сохраняем полную версию
    fg_splash = make_full_square(raw, 432, fill_ratio=1.0)
    fg_splash.save(fg_dir / "ic_launcher_foreground.png")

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

print("Custom launcher icon with background applied cleanly.")
