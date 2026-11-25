"""Tahta boyutları ve her boyutun gemi seti.

Proje önerisindeki üç deney ortamı:

=========  ========  ===================  ====================
Ad         Tahta     Gemi uzunlukları     Toplam gemi hücresi
=========  ========  ===================  ====================
6x6        6 x 6     3, 2, 2              7
8x8        8 x 8     4, 3, 3, 2           12
10x10      10 x 10   5, 4, 3, 3, 2        17 (klasik oyun)
=========  ========  ===================  ====================
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GameConfig:
    """Bir oyun ortamının sabit ayarları."""

    name: str
    size: int
    ship_lengths: tuple[int, ...]

    def __post_init__(self) -> None:
        if self.size < 1:
            raise ValueError("Tahta boyutu en az 1 olmalıdır.")
        if self.size > 26:
            raise ValueError("Sütun harfleri A-Z olduğu için tahta en fazla 26 x 26 olabilir.")
        if not self.ship_lengths:
            raise ValueError("En az bir gemi gereklidir.")
        for length in self.ship_lengths:
            if not 1 <= length <= self.size:
                raise ValueError(f"Gemi uzunluğu {length}, {self.size}x{self.size} tahtaya sığmaz.")
        if sum(self.ship_lengths) > self.size * self.size:
            raise ValueError("Gemilerin toplam uzunluğu tahtadaki hücre sayısını aşıyor.")
        # Gemileri her zaman büyükten küçüğe sakla: aynı filo tek bir biçimde temsil edilir.
        object.__setattr__(self, "ship_lengths", tuple(sorted(self.ship_lengths, reverse=True)))

    @property
    def num_cells(self) -> int:
        return self.size * self.size

    @property
    def total_ship_cells(self) -> int:
        return sum(self.ship_lengths)


CONFIG_6X6 = GameConfig("6x6", 6, (3, 2, 2))
CONFIG_8X8 = GameConfig("8x8", 8, (4, 3, 3, 2))
CONFIG_10X10 = GameConfig("10x10", 10, (5, 4, 3, 3, 2))

CONFIGS: dict[str, GameConfig] = {c.name: c for c in (CONFIG_6X6, CONFIG_8X8, CONFIG_10X10)}


def get_config(name: str | int) -> GameConfig:
    """'6x6', '8x8', '10x10' ya da 6, 8, 10 değerinden yapılandırmayı döndürür."""
    key = f"{name}x{name}" if isinstance(name, int) or str(name).isdigit() else str(name).lower()
    try:
        return CONFIGS[key]
    except KeyError:
        raise ValueError(f"Bilinmeyen yapılandırma: {name!r}. Seçenekler: {', '.join(CONFIGS)}") from None
