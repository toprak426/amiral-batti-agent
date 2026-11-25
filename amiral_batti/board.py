"""Oyun ortamının temeli: koordinatlar, gemi yerleşimleri, tahta ve atış kuralları.

Kurallar (proje varsayımları, raporda da açıkça yazılıdır):

* Tahta ``n x n`` karedir. Gemiler yalnızca yatay ya da dikey yerleştirilir.
* Gemiler tahtaya sığmalıdır ve birbirinin üstüne binemez. Yan yana (temas eden)
  gemilere izin verilir (klasik Milton Bradley / Hasbro kuralı).
* Her atışın sonucu ISKALAMA, ISABET ya da BATTI olur. Bir geminin son sağlam
  hücresi vurulduğunda sonuç BATTI olur ve ortam batan geminin uzunluğunu ve
  kapladığı hücreleri bildirir.
* Aynı hücreye ikinci kez atış yapılamaz; tahta dışına atış yapılamaz.

Koordinatlar ``(satır, sütun)`` biçiminde ve 0'dan başlar. Ekranda klasik
gösterim kullanılır: sütun harfi + satır numarası. Örneğin ``(3, 3) -> "D4"``;
D4'ün solu C4, üstü D3, sağı E4, altı D5'tir.
"""

from __future__ import annotations

import string
from dataclasses import dataclass
from enum import Enum
from functools import cached_property, lru_cache
from typing import Iterable

Cell = tuple[int, int]
"""Bir hücre: (satır, sütun), 0 tabanlı."""

COLUMN_LETTERS = string.ascii_uppercase


# --------------------------------------------------------------------------- koordinatlar
def cell_to_label(cell: Cell) -> str:
    """``(3, 3) -> 'D4'``"""
    row, col = cell
    return f"{COLUMN_LETTERS[col]}{row + 1}"


def label_to_cell(label: str) -> Cell:
    """``'D4' -> (3, 3)``. Küçük harf ve boşluklar kabul edilir."""
    text = label.strip().upper()
    if len(text) < 2 or text[0] not in COLUMN_LETTERS or not text[1:].isdigit():
        raise ValueError(f"Geçersiz hücre etiketi: {label!r} (örnek: 'D4')")
    row = int(text[1:]) - 1
    if row < 0:
        raise ValueError(f"Geçersiz hücre etiketi: {label!r} (satırlar 1'den başlar)")
    return row, COLUMN_LETTERS.index(text[0])


def in_bounds(cell: Cell, size: int) -> bool:
    row, col = cell
    return 0 <= row < size and 0 <= col < size


def neighbors(cell: Cell, size: int) -> list[Cell]:
    """Tahta içindeki dört komşu: üst, alt, sol, sağ (bu sırayla)."""
    row, col = cell
    candidates = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
    return [c for c in candidates if in_bounds(c, size)]


def all_cells(size: int) -> list[Cell]:
    """Bütün hücreler, satır satır (A1, B1, ..., A2, ...)."""
    return [(r, c) for r in range(size) for c in range(size)]


# --------------------------------------------------------------------------- atış sonucu
class ShotResult(str, Enum):
    MISS = "miss"
    HIT = "hit"
    SUNK = "sunk"

    @property
    def label_tr(self) -> str:
        return {"miss": "Iskalama", "hit": "İsabet", "sunk": "Battı"}[self.value]

    @property
    def is_hit(self) -> bool:
        return self is not ShotResult.MISS


# --------------------------------------------------------------------------- gemi yerleşimi
@dataclass(frozen=True, order=True)
class Placement:
    """Bir geminin tahtadaki konumu: başlangıç hücresi, uzunluk ve yön."""

    row: int
    col: int
    length: int
    horizontal: bool

    @cached_property
    def cells(self) -> tuple[Cell, ...]:
        if self.horizontal:
            return tuple((self.row, self.col + i) for i in range(self.length))
        return tuple((self.row + i, self.col) for i in range(self.length))

    @property
    def start(self) -> Cell:
        return self.row, self.col

    @property
    def end(self) -> Cell:
        return self.cells[-1]

    def fits(self, size: int) -> bool:
        """K1 (sığma): gemi tahtanın dışına taşmıyor mu?"""
        return in_bounds(self.start, size) and in_bounds(self.end, size)

    def overlaps(self, other: "Placement") -> bool:
        return not set(self.cells).isdisjoint(other.cells)

    @property
    def label(self) -> str:
        """``'C4-E4'`` gibi okunabilir gösterim."""
        if self.length == 1:
            return cell_to_label(self.start)
        return f"{cell_to_label(self.start)}-{cell_to_label(self.end)}"

    def to_dict(self) -> dict:
        return {"start": cell_to_label(self.start), "length": self.length,
                "orientation": "H" if self.horizontal else "V"}

    @classmethod
    def from_dict(cls, data: dict) -> "Placement":
        row, col = label_to_cell(data["start"])
        return cls(row, col, int(data["length"]), data["orientation"].upper() == "H")

    @classmethod
    def from_label(cls, label: str) -> "Placement":
        """``'C4-E4'`` (yatay) ya da ``'B2-B4'`` (dikey) metninden yerleşim üretir."""
        parts = [p for p in label.replace(" ", "").split("-") if p]
        if len(parts) == 1:
            row, col = label_to_cell(parts[0])
            return cls(row, col, 1, True)
        if len(parts) != 2:
            raise ValueError(f"Geçersiz gemi gösterimi: {label!r} (örnek: 'C4-E4')")
        (r1, c1), (r2, c2) = sorted((label_to_cell(parts[0]), label_to_cell(parts[1])))
        if r1 == r2:
            return cls(r1, c1, c2 - c1 + 1, True)
        if c1 == c2:
            return cls(r1, c1, r2 - r1 + 1, False)
        raise ValueError(f"Gemi yatay ya da dikey olmalıdır: {label!r}")

    def __repr__(self) -> str:
        return f"Placement({self.label})"


@lru_cache(maxsize=None)
def all_placements(board_size: int, length: int) -> tuple[Placement, ...]:
    """``length`` uzunluğundaki bir geminin tahtaya sığan bütün konumları.

    Önce yatay, sonra dikey konumlar; her biri satır satır sıralıdır. Uzunluğu 1
    olan gemide yatay ve dikey aynı konum olduğu için yalnızca bir kez sayılır.
    ``n x n`` tahtada sayı ``2 * n * (n - length + 1)``'dir.
    """
    result = []
    for horizontal in (True, False):
        if length == 1 and not horizontal:
            break
        for row in range(board_size):
            for col in range(board_size):
                placement = Placement(row, col, length, horizontal)
                if placement.fits(board_size):
                    result.append(placement)
    return tuple(result)


# --------------------------------------------------------------------------- tahta
class InvalidShotError(ValueError):
    """Tahta dışına ya da daha önce atış yapılmış bir hücreye atış."""


@dataclass(frozen=True)
class ShotOutcome:
    """Bir atışın ortam tarafından bildirilen sonucu."""

    cell: Cell
    result: ShotResult
    sunk_ship: Placement | None = None

    @property
    def label(self) -> str:
        return cell_to_label(self.cell)

    def describe(self) -> str:
        text = f"{self.label}: {self.result.label_tr}"
        if self.sunk_ship is not None:
            text += f" ({self.sunk_ship.length} uzunluğunda gemi, {self.sunk_ship.label})"
        return text

    def to_dict(self) -> dict:
        return {"cell": self.label, "result": self.result.value,
                "sunk": self.sunk_ship.to_dict() if self.sunk_ship else None}

    @classmethod
    def from_dict(cls, data: dict) -> "ShotOutcome":
        sunk = Placement.from_dict(data["sunk"]) if data.get("sunk") else None
        return cls(label_to_cell(data["cell"]), ShotResult(data["result"]), sunk)


class Board:
    """Rakibin gizli tahtası: gemilerin gerçek yerleri ve atış kuralları.

    Ajanlar bu sınıfa doğrudan erişmez; yalnızca :class:`~amiral_batti.observation.Observation`
    üzerinden atış sonuçlarını görür. Oyun döngüsü (``game.py``) ``fire`` çağrısını yapar.
    """

    def __init__(self, size: int, placements: Iterable[Placement]):
        self.size = size
        self.placements: tuple[Placement, ...] = tuple(placements)
        self._ship_at: dict[Cell, int] = {}
        for index, placement in enumerate(self.placements):
            if not placement.fits(size):
                raise ValueError(f"Gemi tahtaya sığmıyor: {placement.label}")
            for cell in placement.cells:
                if cell in self._ship_at:
                    other = self.placements[self._ship_at[cell]]
                    raise ValueError(f"Gemiler çakışıyor: {placement.label} ve {other.label}")
                self._ship_at[cell] = index
        self._remaining = [p.length for p in self.placements]
        self._shots: dict[Cell, ShotResult] = {}
        self._sunk_count = 0

    # -- bilgi
    @property
    def ship_lengths(self) -> tuple[int, ...]:
        return tuple(sorted((p.length for p in self.placements), reverse=True))

    @property
    def ship_cells(self) -> frozenset[Cell]:
        return frozenset(self._ship_at)

    def ship_at(self, cell: Cell) -> Placement | None:
        index = self._ship_at.get(cell)
        return None if index is None else self.placements[index]

    @property
    def shots_fired(self) -> int:
        return len(self._shots)

    @property
    def all_sunk(self) -> bool:
        return self._sunk_count == len(self.placements)

    def copy(self) -> "Board":
        """Aynı gemi yerleşimiyle, hiç atış yapılmamış yeni bir tahta."""
        return Board(self.size, self.placements)

    # -- kurallar
    def fire(self, cell: Cell) -> ShotOutcome:
        """Bir hücreye ateş eder ve sonucu döndürür."""
        cell = (int(cell[0]), int(cell[1]))
        if not in_bounds(cell, self.size):
            raise InvalidShotError(f"Tahta dışına atış: {cell}")
        if cell in self._shots:
            raise InvalidShotError(f"Bu hücreye daha önce atış yapıldı: {cell_to_label(cell)}")

        index = self._ship_at.get(cell)
        if index is None:
            self._shots[cell] = ShotResult.MISS
            return ShotOutcome(cell, ShotResult.MISS)

        self._remaining[index] -= 1
        if self._remaining[index] == 0:
            self._sunk_count += 1
            self._shots[cell] = ShotResult.SUNK
            return ShotOutcome(cell, ShotResult.SUNK, self.placements[index])
        self._shots[cell] = ShotResult.HIT
        return ShotOutcome(cell, ShotResult.HIT)

    def __repr__(self) -> str:
        ships = ", ".join(p.label for p in self.placements)
        return f"Board({self.size}x{self.size}: {ships})"
