"""Rastgele ajan (alt sınır / baseline).

Her turda henüz ateş edilmemiş hücrelerden birini eşit olasılıkla seçer.
Uygulamada oyun başında bütün hücreler karıştırılır ve sırayla ateş edilir;
bu, her turda kalan hücrelerden düzgün (uniform) seçim yapmakla aynı dağılımı verir
ama tur başına O(1) çalışır.
"""

from __future__ import annotations

from ..board import Cell, all_cells
from ..observation import Observation
from .base import Agent


class RandomAgent(Agent):
    name = "random"

    def __init__(self, seed: int | str | None = None):
        super().__init__(seed)
        self._order: list[Cell] = []
        self._ready = False

    def reset(self, observation: Observation, seed: int | str | None = None) -> None:
        super().reset(observation, seed)
        self._order = all_cells(observation.size)
        self.rng.shuffle(self._order)
        self._ready = True

    def select_shot(self, observation: Observation) -> Cell:
        if not self._ready:
            self.reset(observation)  # reset çağrılmadan kullanıldıysa
        while self._order:
            cell = self._order.pop()
            if not observation.is_shot(cell):
                return cell
        raise RuntimeError("Ateş edilecek hücre kalmadı.")
