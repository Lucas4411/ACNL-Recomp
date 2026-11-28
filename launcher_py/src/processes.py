"""Processos externos e ações de arquivo (equivalentes ao launcher PS)."""
from __future__ import annotations

import os
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QProcess, QProcessEnvironment


def format_duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    if seconds < 60:
        return f"{seconds} s"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours} h {minutes} min"
    days, hours = divmod(hours, 24)
    return f"{days} d {hours} h"


def format_bytes(size: float) -> str:
    if size <= 0:
        return "—"
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}"
        size /= 1024
    return "—"


def to_qt_env(values: dict[str, str]) -> QProcessEnvironment:
    environment = QProcessEnvironment()
    for key, value in values.items():
        environment.insert(key, value)
    return environment


def prepare_compiler_env() -> dict[str, str]:
    """Coloca w64devkit/MinGW na frente do PATH, como o launcher fazia."""
    env = os.environ.copy()
    roots = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "ACNL-Recomp" / "tools" / "w64devkit" / "bin",
        Path("C:/msys64/mingw64/bin"),
        Path("C:/mingw64/bin"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "ACNL-Recomp" / "mingw64" / "bin",
    ]
    for folder in roots:
        if (folder / "gcc.exe").is_file():
            env["PATH"] = str(folder) + os.pathsep + env.get("PATH", "")
            break
    return env


def game_arguments(paths, config, rom: Path) -> list[str]:
    args = [
        str(rom),
        "--recompiled", str(paths.output),
        "--renderer", str(config.get("Renderer", "vulkan")),
        "--rasterizer", str(config.get("Rasterizer", "hardware")),
        "--scale", str(int(config.get("Scale", 3))),
        "--data", str(paths.game_data),
    ]
    if config.get("New3DS"):
        args.append("--new3ds")
    if config.get("Mute"):
        args.append("--mute")
    return args


def start_game(paths, config, rom: Path) -> QProcess:
    process = QProcess()
    env = prepare_compiler_env()
    env["ZAKURO_SHADER_JIT"] = "0"
    process.setProcessEnvironment(to_qt_env(env))
    process.setWorkingDirectory(str(paths.project_root))
    process.start(str(paths.zakuro), game_arguments(paths, config, rom))
    return process


def clean_objects(paths) -> None:
    for folder in (paths.output, paths.output / "hand"):
        if folder.is_dir():
            for obj in folder.glob("*.o"):
                try:
                    obj.unlink()
                except OSError:
                    pass


def start_recompile(paths, rom: Path, out_log: Path, err_log: Path) -> QProcess:
    clean_objects(paths)
    for log in (out_log, err_log):
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text("", encoding="utf-8")

    process = QProcess()
    process.setProcessEnvironment(to_qt_env(prepare_compiler_env()))
    process.setWorkingDirectory(str(paths.project_root))
    process.setStandardOutputFile(str(out_log))
    process.setStandardErrorFile(str(err_log))
    process.start(str(paths.recompiler), ["build", str(rom), str(paths.output)])
    return process


def kill_tree(pid: int) -> None:
    """Mata o processo e seus filhos (equivalente ao taskkill /T /F)."""
    if os.name == "nt":
        subprocess.run(["taskkill.exe", "/PID", str(pid), "/T", "/F"], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        try:
            os.killpg(os.getpgid(pid), 9)
        except (ProcessLookupError, PermissionError):
            pass


def open_path(path: Path) -> bool:
    if not path.exists():
        return False
    if os.name == "nt":
        os.startfile(str(path))  # noqa: S606
    elif sys_platform() == "darwin":
        subprocess.run(["open", str(path)], check=False)
    else:
        subprocess.run(["xdg-open", str(path)], check=False)
    return True


def open_file(path: Path) -> bool:
    return open_path(path)


def sys_platform() -> str:
    return sys.platform


def backup_save(paths) -> Path | None:
    if not paths.game_data.is_dir():
        return None
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    paths.backups.mkdir(parents=True, exist_ok=True)
    target = paths.backups / f"save-{stamp}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for item in sorted(paths.game_data.rglob("*")):
            if item.is_file():
                archive.write(item, item.relative_to(paths.game_data))
    return target


def recompiler_available(paths) -> bool:
    return paths.recompiler.is_file()


def dll_ready(paths) -> bool:
    return paths.dll.is_file()
