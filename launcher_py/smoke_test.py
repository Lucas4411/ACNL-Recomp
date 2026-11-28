"""Teste rápido de construção/navegação da UI (sem abrir janela visível)."""
import os
import sys

os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from config import Config
from paths import Paths
from toml_config import TomlSettings
from ui import LauncherWindow

app = QApplication([])
paths = Paths()
config = Config(paths.config_file)
toml = TomlSettings(paths.settings_file)
window = LauncherWindow(paths, config, toml)
window.show()

for key in window.pages:
    window._navigate(key)

print("páginas:", list(window.pages))
print("saudação:", window.greeting.text())
print("badge:", window.badge.text())
print("rom:", window.rom_edit.text() or "(nenhuma)")
print("project_root:", paths.project_root)
print("settings:", paths.settings_file)

QTimer.singleShot(200, app.quit)
app.exec()
print("OK")
