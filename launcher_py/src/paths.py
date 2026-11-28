"""Resolução de caminhos para os modos setup e portátil.

Compatível com o launcher PowerShell antigo:
  - o config fica sempre ao lado do executável;
  - a raiz do projeto é detectada subindo até 8 níveis (ou lida de ProjectRoot);
  - settings.toml fica em %APPDATA%\\zakuro ( único estado que não acompanha a pasta ).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

PORTABLE_FLAG = "portable.flag"
TITLE_ID = "0004000000086300"
MAX_UP = 8


def exe_dir() -> Path:
    """Diretório do executável (ou de launcher_py/ quando rodando do fonte)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def is_portable(base: Path | None = None) -> bool:
    """A flag é a única distinção confiável: o JSON existe nos dois modos."""
    base = base or exe_dir()
    return (base / PORTABLE_FLAG).is_file()


def _has_zakuro(folder: Path) -> bool:
    return (folder / "zakuro" / "zakuro.exe").is_file() or (folder / "zakuro.exe").is_file()


def find_project_root(start: Path, saved: str = "") -> Path:
    """Sobe até 8 níveis a partir de start (e do CWD) procurando o Zakuro."""
    if saved:
        candidate = Path(saved).expanduser()
        if candidate.is_dir() and _has_zakuro(candidate):
            return candidate.resolve()

    for origin in (start, Path.cwd()):
        current = origin.resolve()
        for _ in range(MAX_UP + 1):
            if _has_zakuro(current):
                return current
            if current.parent == current:
                break
            current = current.parent
    return start.resolve()


class Paths:
    def __init__(self, base: Path | None = None, saved_root: str = ""):
        self.root = (base or exe_dir()).resolve()
        self.portable = is_portable(self.root)
        self.project_root = find_project_root(self.root, saved_root)

        self.config_file = self.root / "launcher_config.json"
        self.portable_flag = self.root / PORTABLE_FLAG
        self.icon = self.root / "leaf.ico"
        self.readme = self.root / "LEIA-ME.txt"

        self.game_data = self.project_root / "game-data"
        self.output = self.project_root / "output"
        self.tools = self.project_root / "tools"
        self.backups = self.project_root / "backups"
        self.dll = self.output / f"{TITLE_ID}.dll"
        self.hints = self.output / f"{TITLE_ID}.hints"
        self.zakuro = self.project_root / "zakuro" / "zakuro.exe"
        if not self.zakuro.is_file():
            self.zakuro = self.project_root / "zakuro.exe"

        self.recompiler = self._find_recompiler()
        self.bootstrap = self.root / "ACNL-Bootstrap.exe"
        self.log = self.game_data / "zakuro.log"

        appdata = Path(os.environ.get("APPDATA", Path.home() / ".config"))
        self.settings_file = appdata / "zakuro" / "settings.toml"

    def _find_recompiler(self) -> Path:
        candidates = [
            self.project_root / "3dsrecomp" / "target" / "release" / "3dsrecomp.exe",
            self.project_root / "3dsrecomp" / "target" / "debug" / "3dsrecomp.exe",
            self.project_root / "3dsrecomp.exe",
        ]
        return next((p for p in candidates if p.is_file()), candidates[0])

    def find_rom(self, saved: str = "") -> Path | None:
        if saved:
            candidate = Path(saved).expanduser()
            if candidate.is_file():
                return candidate
        for folder in dict.fromkeys([self.project_root, self.root]):
            for pattern in ("*.3ds", "*.cxi"):
                matches = sorted(folder.glob(pattern))
                if matches:
                    return matches[0]
        return None

    def ensure_dirs(self) -> None:
        for folder in (self.game_data, self.output, self.backups):
            folder.mkdir(parents=True, exist_ok=True)

    def mark_portable(self) -> None:
        if self.portable:
            self.portable_flag.touch(exist_ok=True)

    def describe(self) -> str:
        return "Portátil" if self.portable else "Setup"
