import re
from pathlib import Path

ROOT = Path("firefox/mobile/android")

# Замена основных фиолетовых/индиго акцентов Photon и Acorn на красные
COLOR_MAP = {
    "#ff9550ff": "#ffff3b30",
    "#ff8040ff": "#ffe53935",
    "#ff592acb": "#ffc62828",
    "#ff45278d": "#ff8e0000",
    "#ff321c64": "#ff5c0000",
    "#ffab71ff": "#ffff6659",
    "#ffc689ff": "#ffff8a80",
    "#ff7542e5": "#ffd32f2f",
    "#ff9059ff": "#fff44336",
    "#9550ff": "#ff3b30",
    "#8040ff": "#e53935",
    "#592acb": "#c62828",
    "#45278d": "#8e0000",
    "#321c64": "#5c0000",
    "#ab71ff": "#ff6659",
    "#c689ff": "#ff8a80",
    "#7542e5": "#d32f2f",
    "#9059ff": "#f44336",
}

KT_MAP = {
    "0xFF9550FF": "0xFFFF3B30",
    "0xFF8040FF": "0xFFE53935",
    "0xFF592ACB": "0xFFC62828",
    "0xFF45278D": "0xFF8E0000",
    "0xFF321C64": "0xFF5C0000",
    "0xFFAB71FF": "0xFFFF6659",
    "0xFFC689FF": "0xFFFF8A80",
    "0xFF7542E5": "0xFFD32F2F",
    "0xFF9059FF": "0xFFF44336",
}

updated_files = 0

for xml_file in ROOT.rglob("colors*.xml"):
    text = xml_file.read_text(encoding="utf-8")
    new_text = text
    for old_hex, new_hex in COLOR_MAP.items():
        new_text = re.sub(re.escape(old_hex), new_hex, new_text, flags=re.IGNORECASE)
    if new_text != text:
        xml_file.write_text(new_text, encoding="utf-8")
        updated_files += 1

for kt_file in ROOT.rglob("*Color*.kt"):
    text = kt_file.read_text(encoding="utf-8")
    new_text = text
    for old_val, new_val in KT_MAP.items():
        new_text = re.sub(re.escape(old_val), new_val, new_text, flags=re.IGNORECASE)
    if new_text != text:
        kt_file.write_text(new_text, encoding="utf-8")
        updated_files += 1

print(f"Red theme applied to {updated_files} files.")
