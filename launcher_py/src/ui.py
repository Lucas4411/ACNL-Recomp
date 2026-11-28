"""Interface PySide6 do launcher — 5 abas, tema e animações do conceito."""
from __future__ import annotations

import datetime as dt
import re
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal, QPropertyAnimation, QEasingCurve, QEvent, QUrl
from PySide6.QtGui import QDesktopServices, QIcon, QKeySequence, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog,
    QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QProgressBar, QPushButton, QScrollArea, QSizePolicy,
    QSlider, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from anim import AnimatedButton, fade_in, pulse
from discord_presence import DiscordPresence
from greetings import display_name, pick

from paths import Paths, TITLE_ID
from processes import (
    backup_save, dll_ready, format_bytes, format_duration, kill_tree, open_file,
    open_path, start_game, start_recompile,
)
from theme import QSS
from toml_config import TomlSettings

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    ASSETS = Path(sys._MEIPASS) / "assets"
else:
    ASSETS = Path(__file__).resolve().parent.parent / "assets"
OUT_LOG = Path(tempfile.gettempdir()) / "acnl-recomp-out.log"
ERR_LOG = Path(tempfile.gettempdir()) / "acnl-recomp-err.log"

RESOLUTIONS = [f"{400 * n}×{240 * n} ({n}x)" for n in range(1, 7)]
LAYOUTS = [
    ("stacked", "Uma sobre a outra (3DS real)"),
    ("side_by_side", "Lado a lado"),
    ("large_top", "Tela grande + pequena ao lado"),
    ("top_only", "Apenas tela superior"),
    ("bottom_only", "Apenas tela inferior"),
]
RENDERERS = [("vulkan", "Vulkan"), ("opengl", "OpenGL")]
RASTERIZERS = [("hardware", "Hardware"), ("software", "Software")]
FILTERS = [("smooth", "Suave"), ("sharp", "Nitido"), ("pixels", "Pixelado")]
TOP_SHAPES = [("console", "Console (4:3)"), ("wide16x9", "Widescreen (16:9)"), ("wide21x9", "Ultrawide (21:9)")]
ORIENTATIONS = [("north", "Norte"), ("east", "Leste"), ("south", "Sul"), ("west", "Oeste")]
STEREOS = [("off", "Desligado"), ("anaglyph", "Anáglifo"), ("side_by_side", "Lado a lado"),
           ("half_side_by_side", "Meio lado a lado"), ("interlaced", "Entrelaçado")]
LANGUAGES = ["japanese", "english", "french", "german", "italian", "spanish",
             "chinese_simplified", "korean", "dutch", "portuguese", "russian", "chinese_traditional"]

KEY_LABELS = [
    ("a", "Botão A"), ("b", "Botão B"), ("x", "Botão X"), ("y", "Botão Y"),
    ("l", "L / R (esquerdo)"), ("r", "L / R (direito)"),
    ("start", "Start"), ("select", "Select"),
    ("up", "Direcional ↑"), ("down", "Direcional ↓"),
    ("left", "Direcional ←"), ("right", "Direcional →"),
    ("circle_up", "Círculo ↑"), ("circle_down", "Círculo ↓"),
    ("circle_left", "Círculo ←"), ("circle_right", "Círculo →"),
    ("c_up", "C-Stick ↑"), ("c_down", "C-Stick ↓"),
    ("c_left", "C-Stick ←"), ("c_right", "C-Stick →"),
    ("zl", "ZL"), ("zr", "ZR"),
]
PAD_OPTIONS = ["East", "South", "North", "West", "LeftTrigger", "RightTrigger",
               "LeftTrigger2", "RightTrigger2", "Start", "Select",
               "DPadUp", "DPadDown", "DPadLeft", "DPadRight"]
PAD_LABELS = [
    ("a", "A / B"), ("b", "B / A"), ("x", "X / Y"), ("y", "Y / X"),
    ("l", "L"), ("r", "R"), ("start", "Start"), ("select", "Select"),
    ("up", "D-pad ↑"), ("down", "D-pad ↓"), ("left", "D-pad ←"), ("right", "D-pad →"),
    ("zl", "ZL"), ("zr", "ZR"),
]


def svg_pixmap(name: str, size: int) -> QPixmap:
    renderer = QSvgRenderer(str(ASSETS / name))
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    renderer.render(painter)
    painter.end()
    return pix


def combo_with(items: list[tuple[str, str]] | list[str], current: str) -> QComboBox:
    box = QComboBox()
    if items and isinstance(items[0], tuple):
        for value, label in items:
            box.addItem(label, value)
        index = box.findData(current)
        if index >= 0:
            box.setCurrentIndex(index)
    else:
        for item in items:
            box.addItem(item)
        if current in items:
            box.setCurrentText(current)
    return box


def card(title: str = "") -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(18, 16, 18, 16)
    layout.setSpacing(10)
    if title:
        label = QLabel(title)
        label.setObjectName("cardTitle")
        layout.addWidget(label)
    return frame, layout


def row(label_text: str, widget: QWidget) -> QWidget:
    wrapper = QWidget()
    layout = QHBoxLayout(wrapper)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(12)
    label = QLabel(label_text)
    label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    layout.addWidget(label)
    layout.addWidget(widget)
    return wrapper


def make_toggle(checked: bool = False) -> QCheckBox:
    box = QCheckBox()
    box.setObjectName("toggle")
    box.setChecked(checked)
    box.setCursor(Qt.PointingHandCursor)
    return box


def hint_text(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("hint")
    label.setWordWrap(True)
    return label


def key_name(key: int) -> str:
    if Qt.Key_0 <= key <= Qt.Key_9:
        return "Digit" + chr(ord("0") + key - int(Qt.Key_0))
    if Qt.Key_A <= key <= Qt.Key_Z:
        return "Key" + chr(ord("A") + key - int(Qt.Key_A))
    names = {
        int(Qt.Key_Up): "ArrowUp", int(Qt.Key_Down): "ArrowDown",
        int(Qt.Key_Left): "ArrowLeft", int(Qt.Key_Right): "ArrowRight",
        int(Qt.Key_Return): "Enter", int(Qt.Key_Backspace): "Backspace",
        int(Qt.Key_Space): "Space", int(Qt.Key_Tab): "Tab",
        int(Qt.Key_Escape): "Escape", int(Qt.Key_Shift): "ShiftLeft",
        int(Qt.Key_Control): "ControlLeft", int(Qt.Key_Alt): "AltLeft",
    }
    for i in range(1, 13):
        names[int(getattr(Qt, f"Key_F{i}"))] = f"F{i}"
    return names.get(int(key), QKeySequence(key).toString() or f"Key_{int(key)}")


class ClickableLabel(QLabel):
    clicked = Signal()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class KeyCaptureDialog(QDialog):
    def __init__(self, current: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Capturar tecla")
        self.setFixedSize(280, 110)
        self.result_key: str | None = None
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Atual: {current}\nPressione a nova tecla (Esc cancela)."))
        layout.addWidget(hint_text("Use teclas simples: letras, números, setas, F1–F12."))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.reject()
            return
        self.result_key = key_name(event.key())
        self.accept()


class LauncherWindow(QMainWindow):
    def __init__(self, paths: Paths, config, toml: TomlSettings):
        super().__init__()
        self.paths = paths
        self.config = config
        self.toml = toml
        self.last_extra = ""
        self.current_greeting = None
        self.last_greeting_at = dt.datetime.min
        self.game_process = None
        self.recomp_process = None
        self.discord = DiscordPresence()
        self.session_start: dt.datetime | None = None
        self.recomp_log_offset = 0
        self.recomp_best = 0

        self.setWindowTitle("Animal Crossing: New Leaf — PC Recompiled Launcher")
        self.setWindowIcon(QIcon(str(ASSETS / "acnl-recomp.ico")))
        self.resize(1180, 760)
        self.setMinimumSize(940, 620)
        self.setStyleSheet(QSS)

        self._build_ui()
        self._connect()
        self._load_controls()
        self._update_status()
        self._update_stats()
        self._apply_animation()

    # ---------------------------------------------------------------- UI ---
    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        outer = QHBoxLayout()
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        root_layout.addLayout(outer)

        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(14, 18, 14, 18)
        side_layout.setSpacing(6)

        brand = QHBoxLayout()
        brand.setContentsMargins(10, 0, 10, 20)
        icon_label = QLabel()
        icon_label.setPixmap(svg_pixmap("icone-transparente.svg", 34))
        icon_label.setFixedSize(34, 34)
        brand.addWidget(icon_label)
        texts = QVBoxLayout()
        name = QLabel("ACNL-Recomp")
        name.setObjectName("brandName")
        sub = QLabel("PC RECOMPILED")
        sub.setObjectName("brandSub")
        texts.addWidget(name)
        texts.addWidget(sub)
        brand.addLayout(texts)
        side_layout.addLayout(brand)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        pages = [
            ("play", "Jogar"), ("graphics", "Gráficos"), ("controls", "Controles"),
            ("stats", "Estatísticas"), ("about", "Sobre"),
        ]
        self.nav_buttons = {}
        for key, title in pages:
            button = AnimatedButton("  " + title)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.setProperty("page", key)
            self.nav_group.addButton(button)
            side_layout.addWidget(button)
            self.nav_buttons[key] = button
        self.nav_buttons["play"].setChecked(True)

        foot = QLabel(f"v3.0.2 · {self.paths.describe()}")
        foot.setObjectName("sideFoot")
        side_layout.addStretch()
        side_layout.addWidget(foot)
        outer.addWidget(sidebar)

        self.stack = QStackedWidget()
        outer.addWidget(self.stack)
        self.pages = {
            "play": self._page_play(),
            "graphics": self._page_graphics(),
            "controls": self._page_controls(),
            "stats": self._page_stats(),
            "about": self._page_about(),
        }
        for page in self.pages.values():
            self.stack.addWidget(page)

        self.status = QLabel("Pronto.")
        self.status.setObjectName("hint")
        self.status.setFixedHeight(22)
        self.status.setContentsMargins(14, 0, 14, 4)
        root_layout.addWidget(self.status)

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._tick)
        self.timer.start()

        self.recomp_timer = QTimer(self)
        self.recomp_timer.setInterval(400)
        self.recomp_timer.timeout.connect(self._recomp_tick)

    def _scroll_page(self) -> tuple[QWidget, QVBoxLayout]:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setObjectName("content")
        inner = QVBoxLayout(content)
        inner.setContentsMargins(30, 26, 30, 20)
        inner.setSpacing(16)
        scroll.setWidget(content)
        layout.addWidget(scroll)
        return page, inner

    def _heading(self, title: str, subtitle: str, layout: QVBoxLayout) -> None:
        h = QLabel(title)
        h.setObjectName("heading")
        sub = QLabel(subtitle)
        sub.setObjectName("sub")
        layout.addWidget(h)
        layout.addWidget(sub)

    def _page_play(self) -> QWidget:
        page, layout = self._scroll_page()

        hello = QWidget()
        hbox = QHBoxLayout(hello)
        hbox.setContentsMargins(0, 0, 0, 0)
        hbox.setSpacing(12)
        self.greeting = ClickableLabel("Bom dia, substituto!")
        self.greeting.setObjectName("greeting")
        self.greeting.setCursor(Qt.PointingHandCursor)
        self.greeting.setWordWrap(True)
        self.badge = QLabel("Manhã · 09:00")
        self.badge.setObjectName("badge")
        hbox.addWidget(self.greeting, 1)
        hbox.addWidget(self.badge)
        layout.addWidget(hello)

        sub = QLabel("Tudo pronto para jogar. Selecione sua ROM e comece uma sessão.")
        sub.setObjectName("sub")
        layout.addWidget(sub)

        grid = QHBoxLayout()
        grid.setSpacing(18)
        left = QVBoxLayout()
        left.setSpacing(16)

        play_card, pl_layout = card("Jogar")
        rom_row = QHBoxLayout()
        self.rom_edit = QLineEdit(self.config.get("RomPath", ""))
        self.rom_edit.setReadOnly(True)
        self.search_button = AnimatedButton("Procurar")
        rom_row.addWidget(self.rom_edit)
        rom_row.addWidget(self.search_button)
        pl_layout.addLayout(rom_row)
        self.play_status = QLabel("Verificando…")
        self.play_status.setObjectName("status")
        pl_layout.addWidget(self.play_status)
        self.play_button = AnimatedButton("▶  JOGAR")
        self.play_button.setObjectName("primary")
        self.play_button.setMinimumHeight(46)
        pl_layout.addWidget(self.play_button)
        recompile_row = QHBoxLayout()
        recompile_row.addWidget(hint_text("Recompilar novamente"))
        self.recompile_button = AnimatedButton("Recompilar")
        recompile_row.addWidget(self.recompile_button)
        pl_layout.addLayout(recompile_row)
        left.addWidget(play_card)

        recomp_card, rc_layout = card("Recompilação")
        self.recomp_status = QLabel("DLL recompilada.")
        self.recomp_status.setObjectName("status")
        rc_layout.addWidget(self.recomp_status)
        self.progress = QProgressBar()
        self.progress.setValue(100 if dll_ready(self.paths) else 0)
        rc_layout.addWidget(self.progress)
        self.recomp_hint = hint_text("")
        rc_layout.addWidget(self.recomp_hint)
        left.addWidget(recomp_card)
        grid.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(16)
        shortcuts, sh_layout = card("Atalhos rápidos")
        self.wide_button = AnimatedButton("Aplicar")
        sh_layout.addWidget(row("Preencher tela (16:9)", self.wide_button))
        self.saves_button = AnimatedButton("Abrir")
        sh_layout.addWidget(row("Abrir pasta de saves", self.saves_button))
        self.backup_button = AnimatedButton("Criar")
        sh_layout.addWidget(row("Backup do save", self.backup_button))
        self.settings_button = AnimatedButton("Editar")
        sh_layout.addWidget(row("settings.toml", self.settings_button))
        right.addWidget(shortcuts)

        tip, tip_layout = card("Dica")
        tip_layout.addWidget(hint_text(
            "F11 — tela cheia · F9 — trocar o layout das telas · "
            "F10 — inverter tela grande e pequena · Tab (segurar) — acelerar o jogo."
        ))
        right.addWidget(tip)
        grid.addLayout(right, 2)
        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _page_graphics(self) -> QWidget:
        page, layout = self._scroll_page()
        self._heading("Gráficos", "Ajuste renderização, telas e efeitos. Aplicações entram em vigor ao iniciar o jogo.", layout)
        grid = QHBoxLayout()
        grid.setSpacing(18)
        left = QVBoxLayout()
        left.setSpacing(16)

        render, r_layout = card("Renderização")
        self.renderer_combo = combo_with(RENDERERS, self.config.get("Renderer", "vulkan"))
        r_layout.addWidget(row("API gráfica", self.renderer_combo))
        self.rasterizer_combo = combo_with(RASTERIZERS, self.config.get("Rasterizer", "hardware"))
        r_layout.addWidget(row("Rasterizador", self.rasterizer_combo))
        resolution_index = max(0, min(5, int(self.config.get("Resolution", 3)) - 1))
        self.resolution_combo = combo_with(RESOLUTIONS, RESOLUTIONS[resolution_index])
        r_layout.addWidget(row("Resolução interna", self.resolution_combo))
        self.scale_slider = QSlider(Qt.Horizontal)
        self.scale_slider.setRange(1, 6)
        self.scale_slider.setValue(int(self.config.get("Scale", 3)))
        r_layout.addWidget(row("Tamanho da janela", self.scale_slider))
        self.filter_combo = combo_with(FILTERS, self.config.get("Filter", "smooth"))
        r_layout.addWidget(row("Filtro", self.filter_combo))
        self.integer_toggle = make_toggle(bool(self.config.get("IntegerScale")))
        r_layout.addWidget(row("Escala inteira", self.integer_toggle))
        left.addWidget(render)

        effects, e_layout = card("3D e efeitos")
        self.stereo_combo = combo_with(STEREOS, self.config.get("Stereo", "off"))
        e_layout.addWidget(row("Estereoscopia", self.stereo_combo))
        self.depth_slider = QSlider(Qt.Horizontal)
        self.depth_slider.setRange(0, 100)
        self.depth_slider.setValue(int(self.config.get("Depth3D", 50)))
        e_layout.addWidget(row("Profundidade 3D", self.depth_slider))
        self.swap_toggle = make_toggle(bool(self.config.get("SwapEyes")))
        e_layout.addWidget(row("Inverter olhos", self.swap_toggle))
        self.textures_toggle = make_toggle(bool(self.config.get("TexturePacks")))
        e_layout.addWidget(row("Texturas HD", self.textures_toggle))
        self.interp_toggle = make_toggle(bool(self.config.get("FrameInterpolation")))
        e_layout.addWidget(row("Interpolaçao de frames", self.interp_toggle))
        self.fps_toggle = make_toggle(bool(self.config.get("ShowFps")))
        e_layout.addWidget(row("Mostrar FPS", self.fps_toggle))
        left.addWidget(effects)
        grid.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(16)
        screens, s_layout = card("Telas")
        self.layout_combo = combo_with(LAYOUTS, self.config.get("Layout", "large_top"))
        s_layout.addWidget(row("Disposição", self.layout_combo))
        self.shape_combo = combo_with(TOP_SHAPES, self.config.get("TopShape", "console"))
        s_layout.addWidget(row("Formato da tela", self.shape_combo))
        self.orientation_combo = combo_with(ORIENTATIONS, self.config.get("Orientation", "north"))
        s_layout.addWidget(row("Orientação", self.orientation_combo))
        self.new3ds_toggle = make_toggle(bool(self.config.get("New3DS")))
        s_layout.addWidget(row("New 3DS", self.new3ds_toggle))
        right.addWidget(screens)

        fill, f_layout = card("Preencher tela")
        f_layout.addWidget(hint_text(
            "Usa apenas a tela superior em 16:9, eliminando as bordas pretas no fullscreen. "
            "No jogo, F10 alterna para a tela inferior."
        ))
        buttons = QHBoxLayout()
        self.fill_button = AnimatedButton("Preencher tela (16:9)")
        self.restore_button = AnimatedButton("Restaurar")
        buttons.addWidget(self.fill_button)
        buttons.addWidget(self.restore_button)
        f_layout.addLayout(buttons)
        right.addWidget(fill)

        apply, a_layout = card()
        self.apply_graphics = AnimatedButton("Aplicar gráficos")
        self.apply_graphics.setObjectName("primary")
        a_layout.addWidget(self.apply_graphics)
        right.addWidget(apply)
        grid.addLayout(right, 2)
        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _page_controls(self) -> QWidget:
        page, layout = self._scroll_page()
        self._heading("Controles", "Clique em uma tecla para capturar a nova combinação.", layout)
        grid = QHBoxLayout()
        grid.setSpacing(18)

        keyboard, k_layout = card("Teclado")
        self.key_table = QTableWidget(len(KEY_LABELS), 2)
        self.key_table.setHorizontalHeaderLabels(["Ação", "Tecla"])
        self.key_table.verticalHeader().setVisible(False)
        self.key_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.key_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.key_buttons = {}
        keys = self.config.section("Keys")
        for index, (name, label) in enumerate(KEY_LABELS):
            self.key_table.setItem(index, 0, QTableWidgetItem(label))
            button = AnimatedButton(keys.get(name, ""))
            button.setObjectName("key")
            button.setCursor(Qt.PointingHandCursor)
            button.clicked.connect(lambda _=False, n=name: self._capture_key(n))
            self.key_table.setCellWidget(index, 1, button)
            self.key_buttons[name] = button
        k_layout.addWidget(self.key_table)
        restore_key = AnimatedButton("Restaurar padrão")
        restore_key.clicked.connect(self._restore_keys)
        k_layout.addWidget(restore_key)
        grid.addWidget(keyboard, 3)

        right = QVBoxLayout()
        right.setSpacing(16)
        pad, p_layout = card("Controle")
        self.pad_table = QTableWidget(len(PAD_LABELS), 2)
        self.pad_table.setHorizontalHeaderLabels(["Ação", "Botão"])
        self.pad_table.verticalHeader().setVisible(False)
        self.pad_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.pad_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.pad_combos = {}
        pad_config = self.config.section("Pad")
        for index, (name, label) in enumerate(PAD_LABELS):
            self.pad_table.setItem(index, 0, QTableWidgetItem(label))
            box = combo_with(PAD_OPTIONS, pad_config.get(name, "East"))
            self.pad_table.setCellWidget(index, 1, box)
            self.pad_combos[name] = box
        p_layout.addWidget(self.pad_table)
        restore_pad = AnimatedButton("Restaurar padrão")
        restore_pad.clicked.connect(self._restore_pad)
        p_layout.addWidget(restore_pad)
        right.addWidget(pad)

        shortcuts, s_layout = card("Atalhos do jogo")
        for label, key in [("Tela cheia", "F11"), ("Trocar layout", "F9"),
                           ("Inverter telas", "F10"), ("Fast-forward", "Tab")]:
            value = QLabel(key)
            value.setObjectName("key")
            s_layout.addWidget(row(label, value))
        right.addWidget(shortcuts)

        save, sv_layout = card()
        self.save_controls = AnimatedButton("Salvar controles")
        self.save_controls.setObjectName("primary")
        sv_layout.addWidget(self.save_controls)
        right.addWidget(save)
        grid.addLayout(right, 2)
        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _page_stats(self) -> QWidget:
        page, layout = self._scroll_page()
        self._heading("Estatísticas", "Seu tempo no vilarejo, sessões e histórico recente.", layout)
        grid = QHBoxLayout()
        grid.setSpacing(18)
        left = QVBoxLayout()
        left.setSpacing(16)

        summary, su_layout = card("Resumo")
        stats_row = QHBoxLayout()
        self.stat_widgets = {}
        for key, caption in [("total", "total jogado"), ("sessions", "sessões"),
                             ("last", "última sessão")]:
            stat = QFrame()
            stat.setObjectName("stat")
            sl = QVBoxLayout(stat)
            value = QLabel("—")
            value.setObjectName("statValue")
            cap = QLabel(caption)
            cap.setObjectName("statCaption")
            sl.addWidget(value)
            sl.addWidget(cap)
            stats_row.addWidget(stat)
            self.stat_widgets[key] = value
        su_layout.addLayout(stats_row)
        self.last_played = hint_text("")
        su_layout.addWidget(self.last_played)
        left.addWidget(summary)

        chart, c_layout = card("Últimos 7 dias")
        self.chart_layout = QHBoxLayout()
        self.chart_layout.setContentsMargins(0, 10, 0, 0)
        self.chart_layout.setSpacing(18)
        self.chart_layout.setAlignment(Qt.AlignBottom)
        c_layout.addLayout(self.chart_layout)
        left.addWidget(chart)

        history, h_layout = card("Histórico recente")
        self.history_table = QTableWidget(0, 2)
        self.history_table.setHorizontalHeaderLabels(["Data", "Duração"])
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        h_layout.addWidget(self.history_table)
        left.addWidget(history)
        grid.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(16)
        actions, a_layout = card("Ações")
        self.stats_saves = AnimatedButton("Abrir")
        a_layout.addWidget(row("Abrir saves", self.stats_saves))
        self.stats_backup = AnimatedButton("Criar")
        a_layout.addWidget(row("Backup do save", self.stats_backup))
        self.stats_log = AnimatedButton("Abrir")
        a_layout.addWidget(row("Abrir log", self.stats_log))
        self.clear_stats = AnimatedButton("Zerar")
        self.clear_stats.setObjectName("danger")
        a_layout.addWidget(row("Zerar estatísticas", self.clear_stats))
        right.addWidget(actions)

        live, l_layout = card("Sessão atual")
        self.live_label = QLabel("Nenhuma sessão ativa")
        self.live_label.setObjectName("status")
        l_layout.addWidget(self.live_label)
        self.live_bar = QProgressBar()
        self.live_bar.setValue(0)
        l_layout.addWidget(self.live_bar)
        l_layout.addWidget(hint_text("O tempo é registrado ao fechar o jogo ou o launcher."))
        right.addWidget(live)
        grid.addLayout(right, 2)
        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _page_about(self) -> QWidget:
        page, layout = self._scroll_page()
        self._heading("Sobre", "Informações, créditos e aviso legal.", layout)
        grid = QHBoxLayout()
        grid.setSpacing(18)
        left = QVBoxLayout()
        left.setSpacing(16)

        brand, b_layout = card()
        brand_row = QHBoxLayout()
        icon = QLabel()
        icon.setPixmap(svg_pixmap("icone-transparente.svg", 72))
        icon.setFixedSize(72, 72)
        brand_row.addWidget(icon)
        texts = QVBoxLayout()
        name = QLabel("ACNL-Recomp")
        name.setObjectName("heading")
        version = QLabel("LAUNCHER v3.0.2")
        version.setObjectName("brandSub")
        texts.addWidget(name)
        texts.addWidget(version)
        brand_row.addLayout(texts)
        b_layout.addLayout(brand_row)
        legal = QLabel(
            "Launcher cross-platform para a recompilação estática de Animal Crossing: New Leaf. "
            "Configura o Zakuro, recompila a ROM com 3dsrecomp e registra seu tempo de jogo."
        )
        legal.setObjectName("legal")
        legal.setWordWrap(True)
        b_layout.addWidget(legal)
        left.addWidget(brand)

        credits, c_layout = card("Créditos")
        for label, value in [
            ("Autor e launcher", "Lucas4411"),
            ("Recompilador", "3dsrecomp · fearkov"),
            ("Runtime HLE", "Zakuro · fearkov"),
            ("Compilador portátil", "w64devkit · skeeto"),
            ("Instalador", "Inno Setup"),
            ("Interface", "PySide6 / Qt"),
        ]:
            c_layout.addWidget(row(label, hint_text(value)))
        left.addWidget(credits)
        grid.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(16)
        notice, n_layout = card("Aviso legal")
        text = QLabel(
            "Este projeto não contém nem distribui ROM, assets, saves ou qualquer material "
            "protegido da Nintendo. É necessário possuir uma cópia legítima do jogo e gerar "
            "seu próprio dump. Animal Crossing e Nintendo 3DS são marcas registradas da "
            "Nintendo Co., Ltd. Projeto sem fins lucrativos, para uso pessoal e preservação."
        )
        text.setObjectName("legal")
        text.setWordWrap(True)
        n_layout.addWidget(text)
        right.addWidget(notice)

        links, l_layout = card("Links")
        self.repo_button = AnimatedButton("GitHub")
        l_layout.addWidget(row("Repositório", self.repo_button))
        self.release_button = AnimatedButton("Baixar")
        l_layout.addWidget(row("Releases", self.release_button))
        self.license_button = AnimatedButton("Ver")
        l_layout.addWidget(row("Licenças de terceiros", self.license_button))
        right.addWidget(links)
        grid.addLayout(right, 2)
        layout.addLayout(grid)
        layout.addStretch()
        return page

    # -------------------------------------------------------------- setup ---
    def _connect(self) -> None:
        for key, button in self.nav_buttons.items():
            button.clicked.connect(lambda _=False, k=key: self._navigate(k))

        self.greeting.clicked.connect(lambda: self._render_greeting())

        self.search_button.clicked.connect(self._choose_rom)
        self.play_button.clicked.connect(self._play)
        self.recompile_button.clicked.connect(self._recompile_toggle)

        self.wide_button.clicked.connect(self._fill_screen)
        self.restore_button.clicked.connect(self._restore_graphics)
        self.saves_button.clicked.connect(lambda: open_path(self.paths.game_data))
        self.backup_button.clicked.connect(self._backup)
        self.settings_button.clicked.connect(lambda: open_file(self.paths.settings_file))

        self.apply_graphics.clicked.connect(self._apply_graphics)
        self.save_controls.clicked.connect(self._save_controls)

        self.stats_saves.clicked.connect(lambda: open_path(self.paths.game_data))
        self.stats_backup.clicked.connect(self._backup)
        self.stats_log.clicked.connect(lambda: open_file(self.paths.log))
        self.clear_stats.clicked.connect(self._clear_stats)

        self.repo_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://github.com/Lucas4411/ACNL-Recomp")))
        self.release_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://github.com/Lucas4411/ACNL-Recomp/releases")))
        self.license_button.clicked.connect(lambda: open_file(self.paths.readme))

    def _apply_animation(self) -> None:
        fade_in(self, 320)
        pulse(self.badge)

    def _load_controls(self) -> None:
        self.render_greeting_now()

    # ------------------------------------------------------------ greeting ---
    def _render_greeting(self) -> None:
        # Hora e nome vêm do sistema; não há controles de teste na interface.
        result = pick(dt.datetime.now().hour, display_name(), self.last_extra)
        self.last_extra = result.extra
        self.current_greeting = result
        self.greeting.setText(result.text)
        self.badge.setText(result.badge)
        self.greeting.setProperty("pop", True)
        self.greeting.style().unpolish(self.greeting)
        self.greeting.style().polish(self.greeting)
        QTimer.singleShot(220, self._clear_pop)

    def _clear_pop(self) -> None:
        self.greeting.setProperty("pop", False)
        self.greeting.style().unpolish(self.greeting)
        self.greeting.style().polish(self.greeting)

    def render_greeting_now(self) -> None:
        self._render_greeting()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._render_greeting()

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.WindowActivate:
            now = dt.datetime.now()
            if (now - self.last_greeting_at).total_seconds() > 1.5:
                self._render_greeting()
                self.last_greeting_at = now
        super().changeEvent(event)

    # ----------------------------------------------------------- navigation ---
    def _navigate(self, key: str) -> None:
        page = self.pages[key]
        self.stack.setCurrentWidget(page)
        self._say(f"Aba {self.nav_buttons[key].text().strip()} aberta.")

    def _say(self, message: str) -> None:
        self.status.setText(message)

    # ----------------------------------------------------------------- play ---
    def _update_status(self) -> None:
        rom = self.paths.find_rom(self.config.get("RomPath", ""))
        if rom:
            self.rom_edit.setText(str(rom))
            self.config.set("RomPath", str(rom))
        ready = bool(rom) and dll_ready(self.paths)
        if not rom:
            self.play_button.setText("▶  ROM NECESSÁRIA")
            self.play_button.setEnabled(False)
            self.play_status.setText("Selecione uma ROM .3ds ou .cxi.")
        elif not dll_ready(self.paths):
            self.play_button.setText("▶  RECOMPILAR")
            self.play_button.setEnabled(True)
            self.play_status.setText("DLL ainda não recompilada — clique para recompilar.")
        else:
            self.play_button.setText("▶  JOGAR")
            self.play_button.setEnabled(True)
            self.play_status.setText(f"DLL pronta · {format_bytes(self.paths.dll.stat().st_size)} · {ready and 'pronto' or ''}")

        self.recompile_button.setEnabled(bool(rom))
        self.recomp_status.setText("DLL recompilada." if dll_ready(self.paths) else "DLL não encontrada.")
        self.recomp_hint.setText(f"Saída: {self.paths.output}")
        self._say(f"Raiz do projeto: {self.paths.project_root}")

    def _choose_rom(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Selecionar ROM", str(self.paths.project_root),
                                               "ROM 3DS (*.3ds *.cxi);;Todos os arquivos (*.*)")
        if path:
            self.config.set("RomPath", path)
            self.config.save()
            self.rom_edit.setText(path)
            self._update_status()
            self._say("ROM selecionada.")

    def _play(self) -> None:
        rom = self.paths.find_rom(self.config.get("RomPath", ""))
        if not rom:
            QMessageBox.warning(self, "ROM necessária", "Selecione uma ROM antes de jogar.")
            return
        if self.game_process and self.game_process.state() != 0:
            QMessageBox.information(self, "Jogo em execução", "O jogo já está aberto.")
            return
        if not self.paths.zakuro.is_file():
            QMessageBox.warning(
                self, "Zakuro não encontrado",
                "O runtime Zakuro não foi instalado.\n"
                "Execute o ACNL-Bootstrap.exe (Atualizar dependências) antes de jogar.",
            )
            return
        if not dll_ready(self.paths):
            self.toml.write(self.config)
            self.config.save()
            self._recompile_toggle()
            return

        self.toml.write(self.config)
        self.config.save()
        self.game_process = start_game(self.paths, self.config, rom)
        self.session_start = dt.datetime.now()
        self.discord.start(display_name(), rom.name)
        stats = self.config.section("Stats")
        stats["Sessions"] = int(stats.get("Sessions", 0)) + 1
        stats["LastPlayed"] = self.session_start.isoformat()
        self.config.save()
        self.play_button.setEnabled(False)
        self.recompile_button.setEnabled(False)
        self._say(f"Iniciando {rom.name}…")

    def _recompile_toggle(self) -> None:
        if self.recomp_process and self.recomp_process.state() != 0:
            pid = self.recomp_process.processId()
            if pid:
                kill_tree(pid)
            self.recomp_process = None
            self.recomp_timer.stop()
            self.recompile_button.setText("Recompilar")
            self._say("Recompilação cancelada.")
            return

        rom = self.paths.find_rom(self.config.get("RomPath", ""))
        if not rom:
            QMessageBox.warning(self, "ROM necessária", "Selecione uma ROM antes de recompilar.")
            return
        if not self.paths.recompiler.is_file():
            QMessageBox.warning(self, "3dsrecomp não encontrado", str(self.paths.recompiler))
            return

        self.recomp_log_offset = 0
        self.recomp_best = 0
        self.progress.setValue(0)
        self.recomp_status.setText("Analisando a ROM…")
        self.recompile_button.setText("Cancelar")
        self.play_button.setEnabled(False)
        self.recomp_process = start_recompile(self.paths, rom, OUT_LOG, ERR_LOG)
        self.recomp_timer.start()
        self._say("Recompilação iniciada.")

    def _recomp_tick(self) -> None:
        process = self.recomp_process
        if process is None:
            self.recomp_timer.stop()
            return

        if OUT_LOG.is_file():
            text = OUT_LOG.read_text(encoding="utf-8", errors="replace")
            new = text[self.recomp_log_offset:]
            self.recomp_log_offset = len(text)
            matches = re.findall(r"compiled\s+(\d+)\s+(?:of\s+)?(\d+)", new, re.I)
            if matches:
                done, total = matches[-1]
                if int(total) > 0:
                    self.recomp_best = max(self.recomp_best, int(100 * int(done) / int(total)))
                    self.progress.setValue(self.recomp_best)
            if "built" in new.lower() or "installed " in new.lower():
                self.progress.setValue(100)
                self.recomp_status.setText("Finalizando…")

        if ERR_LOG.is_file():
            errors = ERR_LOG.read_text(encoding="utf-8", errors="replace").strip()
            if errors:
                self.recomp_hint.setText("AVISO: " + errors.splitlines()[-1][:120])

        if process.state() == 0:  # QProcess.NotRunning
            self.recomp_timer.stop()
            self.recomp_process = None
            self.recompile_button.setText("Recompilar")
            if dll_ready(self.paths):
                self.progress.setValue(100)
                self.recomp_status.setText("DLL recompilada com sucesso.")
                self._say("Recompilação concluída.")
            else:
                self.recomp_status.setText("Falha na recompilação.")
                self._say("Recompilação falhou — veja recomp-err.log.")
            self._update_status()

    def _fill_screen(self) -> None:
        self.layout_combo.setCurrentIndex(self.layout_combo.findData("top_only"))
        self.shape_combo.setCurrentIndex(self.shape_combo.findData("wide16x9"))
        self._apply_graphics()
        self._say("Preset 16:9 aplicado. Use F10 no jogo para inverter as telas.")

    def _restore_graphics(self) -> None:
        self.resolution_combo.setCurrentText(RESOLUTIONS[2])
        self.scale_slider.setValue(3)
        self.filter_combo.setCurrentIndex(0)
        self.layout_combo.setCurrentIndex(self.layout_combo.findData("large_top"))
        self.shape_combo.setCurrentIndex(self.shape_combo.findData("console"))
        self.orientation_combo.setCurrentIndex(0)
        self.stereo_combo.setCurrentIndex(0)
        self.depth_slider.setValue(50)
        self.integer_toggle.setChecked(False)
        self.swap_toggle.setChecked(False)
        self.textures_toggle.setChecked(True)
        self.interp_toggle.setChecked(False)
        self.fps_toggle.setChecked(False)
        self.new3ds_toggle.setChecked(False)
        self._apply_graphics()

    def _apply_graphics(self) -> None:
        self.config.set("Renderer", self.renderer_combo.currentData())
        self.config.set("Rasterizer", self.rasterizer_combo.currentData())
        self.config.set("Resolution", self.resolution_combo.currentIndex() + 1)
        self.config.set("Scale", self.scale_slider.value())
        self.config.set("Filter", self.filter_combo.currentData())
        self.config.set("IntegerScale", self.integer_toggle.isChecked())
        self.config.set("Stereo", self.stereo_combo.currentData())
        self.config.set("Depth3D", self.depth_slider.value())
        self.config.set("SwapEyes", self.swap_toggle.isChecked())
        self.config.set("TexturePacks", self.textures_toggle.isChecked())
        self.config.set("FrameInterpolation", self.interp_toggle.isChecked())
        self.config.set("ShowFps", self.fps_toggle.isChecked())
        self.config.set("Layout", self.layout_combo.currentData())
        self.config.set("TopShape", self.shape_combo.currentData())
        self.config.set("Orientation", self.orientation_combo.currentData())
        self.config.set("New3DS", self.new3ds_toggle.isChecked())
        self.toml.write(self.config)
        self.config.save()
        self._say("Gráficos aplicados e salvos.")

    # ------------------------------------------------------------- controls ---
    def _capture_key(self, name: str) -> None:
        dialog = KeyCaptureDialog(self.config.section("Keys").get(name, ""), self)
        if dialog.exec() == QDialog.Accepted and dialog.result_key:
            self.config.section("Keys")[name] = dialog.result_key
            self.key_buttons[name].setText(dialog.result_key)
            self._say(f"{name} → {dialog.result_key}")

    def _restore_keys(self) -> None:
        from config import DEFAULTS
        for name, value in DEFAULTS["Keys"].items():
            self.config.section("Keys")[name] = value
            self.key_buttons[name].setText(value)
        self._say("Teclas restauradas (salve para persistir).")

    def _restore_pad(self) -> None:
        from config import DEFAULTS
        for name, value in DEFAULTS["Pad"].items():
            self.pad_combos[name].setCurrentText(value)
        self._say("Controle restaurado (salve para persistir).")

    def _save_controls(self) -> None:
        for name, box in self.pad_combos.items():
            self.config.section("Pad")[name] = box.currentText()
        self.toml.write(self.config)
        self.config.save()
        self._say("Controles salvos.")

    # --------------------------------------------------------------- stats ---
    def _update_stats(self) -> None:
        stats = self.config.section("Stats")
        self.stat_widgets["total"].setText(format_duration(float(stats.get("TotalSeconds", 0))))
        self.stat_widgets["sessions"].setText(str(int(stats.get("Sessions", 0))))
        self.stat_widgets["last"].setText(format_duration(float(stats.get("LastSessionSeconds", 0))))
        last = str(stats.get("LastPlayed", ""))
        self.last_played.setText("Última vez: " + (last[:16].replace("T", " ") if last else "nunca"))

        history = stats.get("History", []) or []
        self.history_table.setRowCount(0)
        for item in reversed(history[-7:]):
            date = str(item.get("Date", ""))[:16].replace("T", " ")
            row_index = self.history_table.rowCount()
            self.history_table.insertRow(row_index)
            self.history_table.setItem(row_index, 0, QTableWidgetItem(date))
            self.history_table.setItem(row_index, 1, QTableWidgetItem(format_duration(float(item.get("Seconds", 0)))))

        while self.chart_layout.count():
            item = self.chart_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        recent = history[-7:]
        if not recent:
            self.chart_layout.addWidget(hint_text("Nenhuma sessão registrada ainda..."))
            return

        values = [float(item.get("Seconds", 0)) for item in recent]
        maximum = max(values) or 1
        for index, (item, value) in enumerate(zip(recent, values)):
            container = QVBoxLayout()
            container.setSpacing(4)
            container.setAlignment(Qt.AlignBottom)
            bar = QFrame()
            bar.setFixedWidth(26)
            bar.setStyleSheet(
                f"background: {'#00B894' if index == len(recent) - 1 else '#1F6F5C'}; border-radius: 4px;"
            )
            height = 8 + int((value / maximum) * 88)
            bar.setFixedHeight(height)
            container.addWidget(bar, 0, Qt.AlignBottom)
            date = QLabel(str(item.get("Date", ""))[5:10])
            date.setObjectName("statCaption")
            date.setAlignment(Qt.AlignCenter)
            container.addWidget(date)
            wrapper = QWidget()
            wrapper.setLayout(container)
            self.chart_layout.addWidget(wrapper)
            anim = QPropertyAnimation(bar, b"maximumHeight", self)
            anim.setDuration(500)
            anim.setStartValue(0)
            anim.setEndValue(height)
            anim.setEasingCurve(QEasingCurve.OutCubic)
            anim.start()
            bar._anim = anim

    def _tick(self) -> None:
        if self.game_process and self.game_process.state() != 0 and self.session_start:
            elapsed = (dt.datetime.now() - self.session_start).total_seconds()
            self.live_label.setText(f"Jogando há <b>{format_duration(elapsed)}</b>")
            self.live_bar.setValue(min(100, int(elapsed % 3600 / 36)))
        elif self.session_start and self.game_process and self.game_process.state() == 0:
            self._finish_session()
        elif self.session_start is None:
            self.live_label.setText("Nenhuma sessão ativa")
            self.live_bar.setValue(0)

    def _finish_session(self) -> None:
        self.discord.stop()
        if not self.session_start:
            return
        seconds = max(1.0, (dt.datetime.now() - self.session_start).total_seconds())
        stats = self.config.section("Stats")
        stats["TotalSeconds"] = float(stats.get("TotalSeconds", 0)) + seconds
        stats["LastSessionSeconds"] = seconds
        entries = stats.get("History", []) or []
        entries.append({"Date": dt.datetime.now().isoformat(), "Seconds": seconds})
        stats["History"] = entries[-30:]
        self.config.save()
        self.session_start = None
        self.game_process = None
        self.play_button.setEnabled(True)
        self.recompile_button.setEnabled(True)
        self._update_stats()
        self._say(f"Sessão encerrada: {format_duration(seconds)}")

    def _backup(self) -> None:
        target = backup_save(self.paths)
        if target:
            self._say(f"Backup criado: {target.name}")
            QMessageBox.information(self, "Backup", f"Backup salvo em:\n{target}")
        else:
            QMessageBox.warning(self, "Backup", "Pasta de saves não encontrada.")

    def _clear_stats(self) -> None:
        answer = QMessageBox.question(
            self, "Zerar estatísticas",
            "Zerar todo o histórico de tempo jogado e sessões?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            self.config.set("Stats", {
                "TotalSeconds": 0, "Sessions": 0, "LastPlayed": "",
                "LastSessionSeconds": 0, "History": [],
            })
            self.config.save()
            self._update_stats()
            self._say("Estatísticas zeradas.")

    def closeEvent(self, event) -> None:
        if self.game_process and self.game_process.state() != 0:
            answer = QMessageBox.question(
                self, "Jogo em execução",
                "O jogo ainda está aberto. Encerrar a sessão e sair?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes,
            )
            if answer != QMessageBox.Yes:
                event.ignore()
                return
            self._finish_session()
        if self.recomp_process and self.recomp_process.state() != 0:
            answer = QMessageBox.question(
                self, "Recompilação em andamento",
                "A recompilação ainda está rodando. Cancelar e sair?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes,
            )
            if answer != QMessageBox.Yes:
                event.ignore()
                return
            pid = self.recomp_process.processId()
            if pid:
                kill_tree(pid)
        try:
            self.toml.write(self.config)
        except OSError as error:
            self._say(f"Não foi possível salvar settings.toml: {error}")
        self.config.save()
        self.discord.close()
        event.accept()
