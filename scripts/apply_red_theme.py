from pathlib import Path
import re

ROOT = Path("firefox/mobile/android")

LIGHT_XML = {
    "fx_mobile_layer_color_1": "#FFFFF6F5",
    "fx_mobile_layer_color_2": "#FFFFEAE8",
    "fx_mobile_layer_color_3": "#FFFFDAD7",
    "fx_mobile_layer_color_accent": "#FFFF0800",
    "fx_mobile_layer_color_accent_nonopaque": "#99FF0800",
    "fx_mobile_layer_color_accent_opaque": "#FFFFD6D4",
    "fx_mobile_action_color_primary": "#FFFF0800",
    "fx_mobile_text_color_primary": "#FF260907",
    "fx_mobile_text_color_secondary": "#FF6E3B36",
    "fx_mobile_text_color_accent": "#FFC40600",
    "fx_mobile_icon_color_accent_violet": "#FFC40600",
    "fx_mobile_border_color_primary": "#FFE8BDB9",
}

DARK_XML = {
    "fx_mobile_layer_color_1": "#FF160B06",
    "fx_mobile_layer_color_2": "#FF23120A",
    "fx_mobile_layer_color_3": "#FF321A0E",
    "fx_mobile_layer_color_accent": "#FFC04000",
    "fx_mobile_layer_color_accent_nonopaque": "#99C04000",
    "fx_mobile_layer_color_accent_opaque": "#FF4A1B05",
    "fx_mobile_action_color_primary": "#FFC04000",
    "fx_mobile_text_color_primary": "#FFFCEEE8",
    "fx_mobile_text_color_secondary": "#FFD4AEA0",
    "fx_mobile_text_color_accent": "#FFFF7A3D",
    "fx_mobile_icon_color_accent_violet": "#FFFF7A3D",
    "fx_mobile_border_color_primary": "#FF572E1B",
}

LIGHT_COMPOSE = {
    "layer1": "0xFFFFF6F5",
    "layer2": "0xFFFFEAE8",
    "layer3": "0xFFFFDAD7",
    "layerAccent": "0xFFFF0800",
    "layerAccentNonOpaque": "0x99FF0800",
    "layerAccentOpaque": "0xFFFFD6D4",
    "actionPrimary": "0xFFFF0800",
    "actionPrimaryDisabled": "0x66FF0800",
    "textPrimary": "0xFF260907",
    "textSecondary": "0xFF6E3B36",
    "textAccent": "0xFFC40600",
    "iconAccentViolet": "0xFFC40600",
    "borderPrimary": "0xFFE8BDB9",
    "borderAccent": "0xFFFF0800",
}

DARK_COMPOSE = {
    "layer1": "0xFF160B06",
    "layer2": "0xFF23120A",
    "layer3": "0xFF321A0E",
    "layerAccent": "0xFFC04000",
    "layerAccentNonOpaque": "0x99C04000",
    "layerAccentOpaque": "0xFF4A1B05",
    "actionPrimary": "0xFFC04000",
    "actionPrimaryDisabled": "0x66C04000",
    "textPrimary": "0xFFFCEEE8",
    "textSecondary": "0xFFD4AEA0",
    "textAccent": "0xFFFF7A3D",
    "iconAccentViolet": "0xFFFF7A3D",
    "borderPrimary": "0xFF572E1B",
    "borderAccent": "0xFFC04000",
}


def replace_xml(text: str, mapping: dict[str, str]) -> tuple[str, int]:
    hits = 0
    for name, color in mapping.items():
        pattern = rf'(<color\s+name="{re.escape(name)}"[^>]*>)[^<]+(</color>)'
        text, n = re.subn(pattern, rf"\g<1>{color}\g<2>", text)
        hits += n
    return text, hits


def replace_in_call(text: str, fn_name: str, mapping: dict[str, str]) -> tuple[str, int]:
    start = text.find(f"{fn_name}(")
    if start == -1:
        return text, 0
    depth = 0
    end = -1
    for i in range(start + len(fn_name), len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end == -1:
        return text, 0

    block = text[start:end]
    hits = 0
    for token, hex_val in mapping.items():
        pattern = rf"(\b{re.escape(token)}\s*=\s*)Color\(\s*0x[0-9A-Fa-f]{{8}}\s*\)"
        block, n = re.subn(pattern, rf"\g<1>Color({hex_val})", block)
        hits += n
    return text[:start] + block + text[end:], hits


xml_hits = 0
for path in ROOT.rglob("*.xml"):
    pos = path.as_posix()
    if "res/values" not in pos:
        continue
    mapping = DARK_XML if "values-night" in pos else LIGHT_XML
    text = path.read_text(encoding="utf-8", errors="ignore")
    updated, n = replace_xml(text, mapping)
    xml_hits += n
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        print(f"XML updated: {path}")

kt_hits = 0
for path in ROOT.rglob("*.kt"):
    pos = path.as_posix()
    if "compose" not in pos and "theme" not in pos.lower():
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    updated, n1 = replace_in_call(text, "lightColorPalette", LIGHT_COMPOSE)
    updated, n2 = replace_in_call(updated, "darkColorPalette", DARK_COMPOSE)
    kt_hits += n1 + n2
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        print(f"KT updated: {path}")

print(f"Total replacements -> XML: {xml_hits}, KT: {kt_hits}")
if xml_hits == 0 and kt_hits == 0:
    raise SystemExit("Ни один цвет не заменился — проверьте имена функций и токенов.")
