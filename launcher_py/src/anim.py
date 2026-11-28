"""Animações Qt sem QGraphicsOpacityEffect.

O QGraphicsOpacityEffect cria uma camada de composição que, em alguns
widgets (principalmente QScrollArea), só é repintada depois de um evento de
mouse — deixando a UI preta até você passar o cursor por cima. Por isso as
animações aqui usam apenas propriedades normais do QWidget.
"""
from __future__ import annotations

from PySide6.QtCore import Property, QEasingCurve, QPointF, QPropertyAnimation, QTimer, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QPushButton, QWidget


def fade_in(widget: QWidget, duration: int = 320, delay: int = 0) -> None:
    """Fade de entrada da janela inteira (windowOpacity), sem camada extra.

    Para widgets filhos não faz nada: animar opacidade de filhos dentro de
    layouts é justamente o que causava o problema de renderização.
    """
    if not widget.isWindow():
        return

    def run() -> None:
        anim = QPropertyAnimation(widget, b"windowOpacity", widget)
        anim.setDuration(duration)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        widget._fade_anim = anim

    if delay:
        QTimer.singleShot(delay, run)
    else:
        run()


def pulse(widget: QWidget, duration: int = 2600) -> None:
    """Pulsação discreta da cor do texto, via QVariantAnimation (sem effect)."""
    anim = QVariantAnimation(widget)
    anim.setDuration(duration)
    anim.setStartValue(0.65)
    anim.setKeyValueAt(0.5, 1.0)
    anim.setEndValue(0.65)
    anim.setEasingCurve(QEasingCurve.InOutSine)
    anim.setLoopCount(-1)
    anim.valueChanged.connect(lambda value: widget.setStyleSheet(
        f"color: rgba(61, 220, 132, {value:.2f});"
        "background: #17392E;"
        "border: 1px solid #1E3A2F;"
        "border-radius: 12px;"
        "padding: 4px 10px;"
        "font-size: 11px;"
    ))
    anim.start()
    widget._pulse_anim = anim


def grow_bar(widget: QWidget, target: float, duration: int = 500, delay: int = 0) -> None:
    """Anima a altura de uma barra do gráfico via maximumHeight."""
    full = widget.maximumHeight()
    if full > 100000:
        full = widget.height() or 96

    def run() -> None:
        anim = QPropertyAnimation(widget, b"maximumHeight", widget)
        anim.setDuration(duration)
        anim.setStartValue(0)
        anim.setEndValue(int(full * max(target, 0.01)))
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        widget._grow_anim = anim

    if delay:
        QTimer.singleShot(delay, run)
    else:
        run()


class AnimatedButton(QPushButton):
    """QPushButton com ripple no clique, desenhado direto no paintEvent."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._ripple_pos: QPointF | None = None
        self._ripple_progress = 0.0

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._ripple_pos = QPointF(event.position())
            self._ripple_progress = 0.0
            anim = QPropertyAnimation(self, b"rippleProgress", self)
            anim.setDuration(320)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.OutQuad)
            anim.finished.connect(self._clear_ripple)
            anim.start()
            self._ripple_anim = anim
        super().mousePressEvent(event)

    def _clear_ripple(self):
        self._ripple_pos = None
        self.update()

    def getRippleProgress(self) -> float:
        return self._ripple_progress

    def setRippleProgress(self, value: float) -> None:
        self._ripple_progress = value
        self.update()

    rippleProgress = Property(float, getRippleProgress, setRippleProgress)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self._ripple_pos is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        radius = 10 + 60 * self._ripple_progress
        color = QColor(255, 255, 255, int(90 * (1 - self._ripple_progress)))
        painter.setBrush(color)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(self._ripple_pos, radius, radius)
