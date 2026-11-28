"""Saudações dinâmicas do launcher.

Formato: ``prefixo, nome, complemento`` — por exemplo
``Boa tarde, Lucas Felipe, os nabos estão em alta.``

O prefixo depende da hora, o nome vem do usuário do PC (ou do config) e o
complemento é sorteado entre as frases do período, evitando repetir o
anterior.
"""
from __future__ import annotations

import getpass
import random
from dataclasses import dataclass

PREFIXES = {
    "madrugada": "Boa madrugada",
    "manha": "Bom dia",
    "tarde": "Boa tarde",
    "noite": "Boa noite",
}

LABELS = {
    "madrugada": "Madrugada",
    "manha": "Manhã",
    "tarde": "Tarde",
    "noite": "Noite",
}

EXTRAS = {
    "madrugada": [
        "o vilarejo está dormindo...",
        "sussurros da madrugada.",
        "hora de plantar sonhos.",
        "até as estrelas estão caladas.",
        "um café antes de dormir?",
        "a lua está bem alta hoje.",
    ],
    "manha": [
        "o sol nasceu no seu vilarejo.",
        "café com folhas e um novo dia.",
        "a manhã chegou — vamos colher?",
        "os vizinhos já estão acordados.",
        "bom tempo para regar as flores.",
        "o sino da torre já tocou.",
    ],
    "tarde": [
        "o sino da torre já tocou.",
        "chá da tarde com os vizinhos?",
        "a tarde pede uma caminhada.",
        "bom tempo para pescar.",
        "que tal visitar a praia?",
        "os nabos estão em alta.",
    ],
    "noite": [
        "as lanternas já estão acesas.",
        "o vilarejo brilha à noite.",
        "volte antes do luar terminar.",
        "última sessão do dia?",
        "a fogueira está chamando.",
        "a libélula não morde.",
    ],
}

HOUR_EXTRAS = {
    6: ["o sol está nascendo..."],
    12: ["hora do almoço no vilarejo."],
    18: ["o pôr do sol pintou o céu."],
    23: ["última chamada da noite."],
}


@dataclass
class Greeting:
    text: str
    period: str
    hour: int
    extra: str
    player: str

    @property
    def badge(self) -> str:
        return f"{LABELS[self.period]} · {self.hour:02d}:00"


def period_of(hour: int) -> str:
    if hour < 5:
        return "madrugada"
    if hour < 12:
        return "manha"
    if hour < 18:
        return "tarde"
    return "noite"


def pool_for(hour: int) -> list[str]:
    return EXTRAS[period_of(hour)] + HOUR_EXTRAS.get(hour, [])


def pc_username() -> str:
    try:
        return getpass.getuser() or "substituto"
    except Exception:
        return "substituto"


def display_name() -> str:
    """Nome do usuário do PC, detectado automaticamente."""
    return pc_username() or "substituto"


def pick(hour: int, player: str, last_extra: str = "") -> Greeting:
    period = period_of(hour)
    pool = pool_for(hour)
    candidates = [item for item in pool if item != last_extra] or pool
    extra = random.choice(candidates)
    text = f"{PREFIXES[period]}, {player}, {extra}"
    return Greeting(text=text, period=period, hour=hour, extra=extra, player=player)
