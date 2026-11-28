"""Leitura/escrita do settings.toml do Zakuro.

Mantém as mesmas chaves, ordem e conversões do launcher PowerShell:
  - volume: TOML 0.00–1.00  <->  JSON 0–100
  - hardware_rasterizer: true -> "hardware", false -> "software"
  - recompiled = true é sempre escrito (o Zakuro espera isso)
  - seções desconhecidas são preservadas
"""
from __future__ import annotations

import tomllib
from pathlib import Path

import tomli_w

TOP_KEYS = [
    "language", "renderer", "hardware_rasterizer", "resolution", "texture_packs",
    "frame_interpolation", "recompiled", "scale", "layout", "orientation", "filter",
    "integer_scale", "top_shape", "stereo", "depth_3d", "swap_eyes", "volume",
    "mute", "show_fps",
]

BOOL_FROM_CONFIG = {
    "hardware_rasterizer": ("Rasterizer", "hardware"),
    "texture_packs": "TexturePacks",
    "frame_interpolation": "FrameInterpolation",
    "integer_scale": "IntegerScale",
    "swap_eyes": "SwapEyes",
    "mute": "Mute",
    "show_fps": "ShowFps",
}

STR_FROM_CONFIG = {
    "language": "Language",
    "renderer": "Renderer",
    "layout": "Layout",
    "orientation": "Orientation",
    "filter": "Filter",
    "top_shape": "TopShape",
    "stereo": "Stereo",
}

INT_FROM_CONFIG = {
    "resolution": "Resolution",
    "scale": "Scale",
    "depth_3d": "Depth3D",
}


class TomlSettings:
    def __init__(self, path: Path):
        self.path = Path(path)

    def read(self) -> dict:
        if not self.path.is_file():
            return {}
        try:
            return tomllib.loads(self.path.read_text(encoding="utf-8-sig"))
        except (OSError, tomllib.TOMLDecodeError):
            return {}

    def apply_to_config(self, config) -> None:
        """settings.toml tem prioridade sobre o JSON para gráficos/controles."""
        data = self.read()
        for toml_key, config_key in STR_FROM_CONFIG.items():
            value = data.get(toml_key)
            if isinstance(value, str) and value:
                config.set(config_key, value)

        raster = data.get("hardware_rasterizer")
        if raster is not None:
            config.set("Rasterizer", "hardware" if bool(raster) else "software")

        for toml_key, config_key in BOOL_FROM_CONFIG.items():
            if toml_key == "hardware_rasterizer":
                continue
            value = data.get(toml_key)
            if value is not None:
                config.set(config_key, bool(value))

        for toml_key, config_key in INT_FROM_CONFIG.items():
            value = data.get(toml_key)
            if isinstance(value, (int, float)):
                config.set(config_key, int(value))

        volume = data.get("volume")
        if isinstance(volume, (int, float)):
            config.set("Volume", max(0, min(100, round(float(volume) * 100))))

        for section, target in (("keys", "Keys"), ("pad", "Pad")):
            values = data.get(section)
            if isinstance(values, dict):
                for key, value in values.items():
                    if key in config.section(target) and isinstance(value, str):
                        config.section(target)[key] = value

    def write(self, config) -> None:
        """Reescreve as chaves gerenciadas, preservando o resto do arquivo."""
        existing = self.read()

        managed_top = dict(existing)
        for key in TOP_KEYS:
            managed_top.pop(key, None)

        for key, config_key in STR_FROM_CONFIG.items():
            managed_top[key] = str(config.get(config_key, ""))
        managed_top["hardware_rasterizer"] = config.get("Rasterizer", "hardware") == "hardware"
        for key, config_key in INT_FROM_CONFIG.items():
            managed_top[key] = int(config.get(config_key, 0))
        managed_top["recompiled"] = True
        for key, config_key in BOOL_FROM_CONFIG.items():
            if key == "hardware_rasterizer":
                continue
            managed_top[key] = bool(config.get(config_key, False))
        managed_top["volume"] = round(float(config.get("Volume", 100)) / 100, 2)

        sections = {k: dict(v) for k, v in existing.items() if isinstance(v, dict)}
        for section, target in (("keys", "Keys"), ("pad", "Pad")):
            sections[section] = dict(config.section(target))

        output = {k: managed_top[k] for k in TOP_KEYS if k in managed_top}
        output.update(sections)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(tomli_w.dumps(output), encoding="utf-8")
