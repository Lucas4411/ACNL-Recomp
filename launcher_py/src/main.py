"""Ponto de entrada do launcher ACNL-Recomp (PySide6)."""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from config import Config
from paths import Paths
from toml_config import TomlSettings
from ui import LauncherWindow


def main() -> int:
    # Dá ao processo um AppUserModelID próprio no Windows. Sem isso, a barra
    # de tarefas pode agrupar a janela com o Python/PyInstaller e mostrar o
    # ícone genérico em vez do ícone do ACNL-Recomp.
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "Lucas4411.ACNLRecomp.Launcher"
            )
        except Exception:
            pass

    app = QApplication(sys.argv)
    app.setApplicationName("ACNL-Recomp")
    app.setApplicationDisplayName("ACNL-Recomp Launcher")
    app.setQuitOnLastWindowClosed(True)

    paths = Paths()
    config = Config(paths.config_file)
    config.set("ProjectRoot", str(paths.project_root))
    paths.mark_portable()
    config.save()

    toml = TomlSettings(paths.settings_file)
    toml.apply_to_config(config)
    paths.ensure_dirs()

    window = LauncherWindow(paths, config, toml)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
