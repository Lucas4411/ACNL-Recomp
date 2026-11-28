"""Leitura e gravação do launcher_config.json.

Os nomes das chaves são idênticos aos do launcher PowerShell antigo.
Chaves ausentes são preenchidas com os valores padrão, então configurações
antiges continuam válidas. O nome usado na saudação é sempre o usuário do PC,
detectado automaticamente — não há chave de configuração para ele.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "RomPath": "",
    "ProjectRoot": "",
    "Resolution": 3,
    "Scale": 3,
    "Layout": "large_top",
    "Renderer": "vulkan",
    "Rasterizer": "hardware",
    "Filter": "smooth",
    "IntegerScale": False,
    "TopShape": "console",
    "Orientation": "north",
    "Stereo": "off",
    "Depth3D": 50,
    "SwapEyes": False,
    "TexturePacks": True,
    "FrameInterpolation": False,
    "ShowFps": False,
    "Language": "english",
    "Volume": 100,
    "Mute": False,
    "New3DS": False,
    "Keys": {
        "a": "KeyX", "b": "KeyZ", "x": "KeyS", "y": "KeyA",
        "l": "KeyQ", "r": "KeyW", "start": "Enter", "select": "Backspace",
        "up": "ArrowUp", "down": "ArrowDown", "left": "ArrowLeft", "right": "ArrowRight",
        "circle_up": "KeyI", "circle_down": "KeyK", "circle_left": "KeyJ", "circle_right": "KeyL",
        "zl": "Digit1", "zr": "Digit2",
        "c_up": "KeyT", "c_down": "KeyG", "c_left": "KeyF", "c_right": "KeyH",
    },
    "Pad": {
        "a": "East", "b": "South", "x": "North", "y": "West",
        "l": "LeftTrigger", "r": "RightTrigger", "start": "Start", "select": "Select",
        "up": "DPadUp", "down": "DPadDown", "left": "DPadLeft", "right": "DPadRight",
        "zl": "LeftTrigger2", "zr": "RightTrigger2",
    },
    "Stats": {
        "TotalSeconds": 0,
        "Sessions": 0,
        "LastPlayed": "",
        "LastSessionSeconds": 0,
        "History": [],
    },
}


class Config:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        result = json.loads(json.dumps(DEFAULTS))  # cópia profunda
        if self.path.exists():
            try:
                saved = json.loads(self.path.read_text(encoding="utf-8-sig"))
                if isinstance(saved, dict):
                    self._merge(result, saved)
            except (OSError, json.JSONDecodeError):
                pass
        return result

    @staticmethod
    def _merge(target: dict[str, Any], source: dict[str, Any]) -> None:
        for key, value in source.items():
            if key not in target:
                target[key] = value
            elif isinstance(target[key], dict) and isinstance(value, dict):
                Config._merge(target[key], value)
            else:
                target[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.data[key] = value

    def section(self, key: str) -> dict[str, Any]:
        value = self.data.setdefault(key, {})
        if not isinstance(value, dict):
            self.data[key] = {}
        return self.data[key]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.data, indent=4, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
