import re
from pathlib import Path

# Ограничиваем область поиска ТОЛЬКО интерфейсом Fenix и UI-компонентами,
# чтобы не сломать системные ресурсы GeckoView и тесты при старте
TARGET_DIRS = [
    Path("firefox/mobile/android/fenix/app/src"),
    Path("firefox/mobile/android/android-components/components/compose/base"),
    Path("firefox/mobile/android/android-components/components/ui"),
]

# Замена фиолетовых/индиго акцентов Photon и Acorn на коралловый и цвет красного бутона
COLOR_MAP = {
    # Светлые и яркие акценты (Коралловый для светлой темы и подсветки в темной)
    "#ffab71ff": "#ffff8a80",
    "#ffc689ff": "#ffffb2a8",
    "#ff9550ff": "#ffff5252",
    "#ff9059ff": "#ffff6b6b",
    "#ff8040ff": "#ffe53935",
    "#ff7542e5": "#ffd32f2f",

    # Глубокие оттенки (Цвет красного бутона для темной темы и нажатий)
    "#ff592acb": "#ffb71c1c",
    "#ff45278d": "#ff8e0000",
    "#ff321c64": "#ff5c0000",

    # Варианты без альфа-канала (6 символов)
    "#ab71ff": "#ff8a80",
    "#c689ff": "#ffb2a8",
    "#9550ff": "#ff5252",
    "#9059ff": "#ff6b6b",
    "#8040ff": "#e53935",
    "#7542e5": "#d32f2f",
    "#592acb": "#b71c1c",
    "#45278d": "#8e0000",
    "#321c64": "#5c0000",
}

KT_MAP = {
    "0xFFAB71FF": "0xFFFF8A80",
    "0xFFC689FF": "0xFFFFB2A8",
    "0xFF9550FF": "0xFFFF5252",
    "0xFF9059FF": "0xFFFF6B6B",
    "0xFF8040FF": "0xFFE53935",
    "0xFF7542E5": "0xFFD32F2F",
    "0xFF592ACB": "0xFFB71C1C",
    "0xFF45278D": "0xFF8E0000",
    "0xFF321C64": "0xFF5C0000",
}

updated_files = 0

for base_dir in TARGET_DIRS:
    if not base_dir.exists():
        print(f"Skipping missing dir: {base_dir}")
        continue

    for xml_file in base_dir.rglob("colors*.xml"):
        text = xml_file.read_text(encoding="utf-8")
        new_text = text
        for old_hex, new_hex in COLOR_MAP.items():
            # Используем границы слова/конца значения, чтобы не задеть 8-значные цвета при 6-значной замене
            pattern = re.compile(re.escape(old_hex) + r"(?![0-9a-fA-F])", re.IGNORECASE)
            new_text = pattern.sub(new_hex, new_text)
        if new_text != text:
            xml_file.write_text(new_text, encoding="utf-8")
            updated_files += 1

    for kt_file in base_dir.rglob("*Color*.kt"):
        text = kt_file.read_text(encoding="utf-8")
        new_text = text
        for old_val, new_val in KT_MAP.items():
            pattern = re.compile(re.escape(old_val) + r"(?![0-9a-fA-F])", re.IGNORECASE)
            new_text = pattern.sub(new_val, new_text)
        if new_text != text:
            kt_file.write_text(new_text, encoding="utf-8")
            updated_files += 1

print(f"Coral & Red Bud theme safely applied to {updated_files} files.")
