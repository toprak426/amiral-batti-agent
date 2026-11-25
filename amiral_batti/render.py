"""Tahtayı terminalde metin olarak gösterme (CLI, kayıt izleme ve hata ayıklama için).

Semboller:  ``.`` bilinmiyor   ``o`` ıskalama   ``X`` isabet   ``#`` batan gemi
            ``s`` (yalnızca gemiler gösterilirken) vurulmamış gemi hücresi
"""

from __future__ import annotations

from .board import COLUMN_LETTERS, Board, Cell
from .observation import CellState, Observation

SYMBOLS = {CellState.UNKNOWN: ".", CellState.MISS: "o", CellState.HIT: "X", CellState.SUNK: "#"}
LEGEND = ". bilinmiyor  o ıskalama  X isabet  # batan gemi  s gizli gemi"


def render_grid(size: int, cell_text) -> str:
    """``cell_text(cell) -> str`` fonksiyonuyla etiketli bir ızgara çizer."""
    width = max(2, max(len(cell_text((r, c))) for r in range(size) for c in range(size)) + 1)
    header = "    " + "".join(COLUMN_LETTERS[c].rjust(width) for c in range(size))
    lines = [header]
    for r in range(size):
        row = "".join(cell_text((r, c)).rjust(width) for c in range(size))
        lines.append(f"{r + 1:>3} {row}")
    return "\n".join(lines)


def render_observation(obs: Observation, board: Board | None = None, last: Cell | None = None) -> str:
    """Gözlemi çizer. ``board`` verilirse vurulmamış gemi hücreleri ``s`` ile gösterilir;
    ``last`` hücresi köşeli parantezle işaretlenir."""

    def text(cell: Cell) -> str:
        state = obs.state_of(cell)
        symbol = SYMBOLS[state]
        if state is CellState.UNKNOWN and board is not None and board.ship_at(cell) is not None:
            symbol = "s"
        return f"[{symbol}]" if cell == last else symbol

    return render_grid(obs.size, text)
