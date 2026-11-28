"""Folha de estilo Qt com a identidade visual aprovada no conceito HTML."""
from __future__ import annotations

BG = "#0E1A16"
PANEL = "#142A22"
PANEL2 = "#11221C"
LINE = "#1E3A2F"
ACCENT = "#00B894"
ACCENT2 = "#3DDC84"
TEXT = "#EAF3EE"
MUTED = "#9BAA9F"
DANGER = "#3A2020"

QSS = f"""
* {{ box-sizing: border-box; }}

QMainWindow, QWidget#root {{
    background: {BG};
    color: {TEXT};
    font-family: "Segoe UI", Inter, sans-serif;
    font-size: 13px;
}}

QWidget#titlebar {{
    background: transparent;
    border-bottom: 1px solid {LINE};
}}
QLabel#title {{
    color: {MUTED};
    font-size: 12px;
    padding-left: 8px;
}}
QLabel#titleDot {{
    max-width: 10px; max-height: 10px; min-width: 10px; min-height: 10px;
    border-radius: 5px; background: {ACCENT2}; margin-left: 14px;
}}

QWidget#sidebar {{
    background: {PANEL2};
    border-right: 1px solid {LINE};
}}
QLabel#brandName {{ font-size: 15px; font-weight: 600; }}
QLabel#brandSub {{ color: {MUTED}; font-size: 10px; letter-spacing: 1.5px; }}
QLabel#sideFoot {{ color: #6F8377; font-size: 11px; padding: 10px 12px; }}

QPushButton#nav {{
    background: transparent;
    color: {MUTED};
    border: 0;
    border-left: 3px solid transparent;
    border-radius: 8px;
    padding: 11px 14px;
    text-align: left;
    min-height: 40px;
}}
QPushButton#nav:hover {{ background: #13271F; color: white; }}
QPushButton#nav:checked {{
    background: #17392E;
    color: white;
    border-left: 3px solid {ACCENT2};
}}

QLabel#heading {{ font-size: 24px; font-weight: 600; }}
QLabel#sub {{ color: {MUTED}; font-size: 13px; }}
QLabel#hint {{ color: #6F8377; font-size: 11px; }}
QLabel#greeting {{ font-size: 24px; font-weight: 600; }}
QLabel#greeting:hover {{ color: {ACCENT2}; }}
QLabel#greeting[pop="true"] {{ color: {ACCENT2}; }}
QLabel#badge {{
    color: {ACCENT2};
    background: #17392E;
    border: 1px solid {LINE};
    border-radius: 12px;
    padding: 4px 10px;
    font-size: 11px;
}}
QLabel#cardTitle {{
    color: {MUTED};
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}}
QLabel#statValue {{ font-size: 22px; font-weight: 700; color: {ACCENT2}; }}
QLabel#statCaption {{ color: {MUTED}; font-size: 11px; }}
QLabel#status {{ color: {MUTED}; font-size: 12px; }}
QLabel#status b, QLabel#statusBold {{ color: {ACCENT2}; font-weight: 600; }}
QLabel#key {{ color: {ACCENT2}; font-family: Consolas, monospace; background: #0D1C16; border: 1px solid {LINE}; border-radius: 5px; padding: 4px 8px; }}
QLabel#legal {{ color: {MUTED}; font-size: 12px; }}
QLabel#navActive {{ color: white; font-weight: 600; }}

QFrame#card {{
    background: {PANEL};
    border: 1px solid {LINE};
    border-radius: 14px;
}}
QFrame#card:hover {{ border-color: #2A5A47; }}
QFrame#divider {{ background: #1A2F27; max-height: 1px; }}
QFrame#stat {{ background: #0D1C16; border: 1px solid {LINE}; border-radius: 10px; }}

QPushButton {{
    background: #1D342A;
    color: {TEXT};
    border: 0;
    border-radius: 9px;
    padding: 10px 15px;
    font-weight: 600;
}}
QPushButton:hover {{ background: #26483A; }}
QPushButton:pressed {{ background: #173127; }}
QPushButton#primary {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {ACCENT2}, stop:1 {ACCENT});
    color: #062A21;
    font-size: 15px;
    min-height: 46px;
}}
QPushButton#primary:hover {{ border: 1px solid #9BFFD8; }}
QPushButton#danger {{ background: {DANGER}; color: #FFB4A8; }}
QPushButton#danger:hover {{ background: #4A2828; }}
QPushButton#flat {{ background: transparent; border: 0; padding: 5px; }}

QLineEdit {{
    background: #0D1C16;
    border: 1px solid {LINE};
    border-radius: 9px;
    color: {TEXT};
    padding: 10px 12px;
    selection-background-color: {ACCENT};
}}
QLineEdit:focus {{ border-color: {ACCENT}; }}

QComboBox {{
    background: #0D1C16;
    border: 1px solid {LINE};
    border-radius: 8px;
    color: {TEXT};
    padding: 7px 10px;
    min-width: 130px;
}}
QComboBox:focus {{ border-color: {ACCENT}; }}
QComboBox QAbstractItemView {{
    background: #0D1C16;
    border: 1px solid {LINE};
    selection-background-color: #17392E;
}}

QSlider::groove:horizontal {{
    background: #0B1712; height: 6px; border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {ACCENT2}; width: 16px; height: 16px;
    margin: -5px 0; border-radius: 8px;
}}
QSlider::sub-page:horizontal {{ background: {ACCENT}; border-radius: 3px; }}

QCheckBox#toggle {{
    background: #2C4A3D;
    border: 0;
    border-radius: 10px;
    min-width: 38px; max-width: 38px;
    min-height: 21px; max-height: 21px;
}}
QCheckBox#toggle::indicator {{
    width: 15px; height: 15px; border-radius: 7px;
    background: {MUTED}; margin-left: 3px;
}}
QCheckBox#toggle:checked {{ background: {ACCENT}; }}
QCheckBox#toggle:checked::indicator {{ background: #062A21; margin-left: 20px; }}

QProgressBar {{
    background: #0B1712;
    border: 0;
    border-radius: 8px;
    height: 8px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT}, stop:1 {ACCENT2});
    border-radius: 8px;
}}

QStackedWidget {{
    background: {BG};
}}
QScrollArea {{
    border: 0;
    background: {BG};
}}
QScrollArea > QWidget, QWidget#content {{
    background: {BG};
}}
QTableWidget, QListWidget {{
    background: {BG};
    border: 0;
    color: {TEXT};
    gridline-color: #1A2F27;
}}
QHeaderView::section {{
    background: {PANEL2};
    color: {MUTED};
    border: 0;
    border-bottom: 1px solid #1A2F27;
    padding: 8px;
    font-size: 10px;
    text-transform: uppercase;
}}
QTableWidget::item {{ padding: 8px; border-bottom: 1px solid #1A2F27; }}
QTableWidget::item:selected {{ background: #17392E; }}

QScrollBar:vertical {{ background: {BG}; width: 8px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #2C4A3D; border-radius: 4px; min-height: 20px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

QToolTip {{
    background: #0D1C16;
    border: 1px solid {LINE};
    color: {TEXT};
    padding: 4px;
}}
"""
