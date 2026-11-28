"""Rich Presence do Discord — ativa somente enquanto o jogo está rodando.

O Application ID precisa ser criado em https://discord.com/developers/applications.
A imagem exibida no Discord vem de um asset enviado para esse app no portal
(chave definida em LARGE_IMAGE), não do arquivo .ico local.
"""
from __future__ import annotations

import time

# Application ID do app criado em https://discord.com/developers/applications
CLIENT_ID = "1576357312963150064"

# Nome do asset enviado em "Rich Presence Assets" (dev.portal -> seu app -> Rich Presence).
LARGE_IMAGE = "acnl_recomp"


class DiscordPresence:
    """Wrapper tolerante a falhas: Discord fechado nunca quebra o launcher."""

    def __init__(self, client_id: str = CLIENT_ID) -> None:
        self.client_id = str(client_id or "").strip()
        self.large_image = LARGE_IMAGE
        self._rpc = None
        self._online = False

    @property
    def enabled(self) -> bool:
        return bool(self.client_id)

    def _connect(self) -> bool:
        if not self.enabled:
            return False
        if self._rpc and self._online:
            return True
        try:
            from pypresence import Presence

            self._rpc = Presence(self.client_id)
            self._rpc.connect()
            self._online = True
            return True
        except Exception:
            self._rpc = None
            self._online = False
            return False

    def start(self, player: str, rom_name: str = "") -> None:
        """Mostra 'jogando' com o nome do usuário e o ícone do app."""
        if not self._connect():
            return
        details = "Animal Crossing: New Leaf"
        if rom_name:
            details += f" · {rom_name}"
        try:
            self._rpc.update(
                state=f"Jogando como {player}",
                details=details,
                start=int(time.time()),
                large_image=self.large_image,
                large_text="ACNL-Recomp",
                instance=True,
            )
        except Exception:
            # Discord pode ter sido fechado durante a sessão.
            self._online = False
            self._rpc = None

    def stop(self) -> None:
        """Limpa a presença ao encerrar a sessão de jogo."""
        if not self._rpc or not self._online:
            return
        try:
            self._rpc.clear()
        except Exception:
            pass
        self._online = False

    def close(self) -> None:
        self.stop()
        if self._rpc:
            try:
                self._rpc.close()
            except Exception:
                pass
            self._rpc = None
