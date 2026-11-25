"""Amiral Battı: Olasılıksal Gemi Bulma Ajanı — Yapay Zekâ dersi, Grup 2.

Paket yapısı::

    config.py        tahta boyutları ve gemi setleri (6x6, 8x8, 10x10)
    board.py         koordinatlar, gemi yerleşimi, tahta ve atış kuralları
    observation.py   ajanın gördüğü kısmi gözlem
    game.py          ortak oyun döngüsü (GameSession, play_game)
    generator.py     sabit tohumlu rastgele tahta üretimi
    agents/          ortak ajan arayüzü, rastgele ve hunt-target ajanları
    csp/             CSP modeli ve geri izlemeli (backtracking) çözücü
    probability.py   geçerli yerleşimlerden hücre olasılıkları
    recording.py     oyun kaydı (JSON) ve tekrar oynatma
    experiment.py    toplu deney, metrikler ve özet tablolar
    render.py        terminalde tahta çizimi
    cli.py           komut satırı arayüzü (python -m amiral_batti)
"""

from .board import (Board, Cell, InvalidShotError, Placement, ShotOutcome, ShotResult,
                    all_placements, cell_to_label, label_to_cell)
from .config import CONFIG_6X6, CONFIG_8X8, CONFIG_10X10, CONFIGS, GameConfig, get_config
from .game import GameOverError, GameResult, GameSession, play_game
from .observation import CellState, Observation

__version__ = "0.3.0"

__all__ = [
    "Board", "Cell", "InvalidShotError", "Placement", "ShotOutcome", "ShotResult",
    "all_placements", "cell_to_label", "label_to_cell",
    "CONFIG_6X6", "CONFIG_8X8", "CONFIG_10X10", "CONFIGS", "GameConfig", "get_config",
    "GameOverError", "GameResult", "GameSession", "play_game",
    "CellState", "Observation",
]
