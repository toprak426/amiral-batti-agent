"""Bütün ajanların ortak arayüzü.

Bir ajan her turda gözlemi (:class:`Observation`) alır ve bir hücre seçer.
Oyun döngüsü atışı yapar, sonucu gözleme işler ve ``update`` ile ajana bildirir.

Yeni bir ajan yazmak için ``select_shot`` metodunu tanımlamak yeterlidir::

    class BenimAjanim(Agent):
        name = "benim_ajanim"

        def select_shot(self, observation):
            return observation.unshot_cells()[0]
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod

from ..board import Cell, ShotOutcome
from ..observation import Observation


class Agent(ABC):
    """Amiral Battı ajanlarının temel sınıfı."""

    name: str = "agent"

    def __init__(self, seed: int | str | None = None):
        self.seed = seed
        self.rng = random.Random(seed)

    def reset(self, observation: Observation, seed: int | str | None = None) -> None:
        """Her yeni oyunun başında çağrılır.

        ``seed`` verilirse ajanın rastgele sayı üreteci yeniden tohumlanır; böylece
        aynı tahta + aynı tohum her zaman aynı oyunu verir (tekrarlanabilirlik).
        Alt sınıflar oyun içi durumlarını burada sıfırlamalı ve ``super().reset`` çağırmalıdır.
        """
        if seed is not None:
            self.rng.seed(seed)

    @abstractmethod
    def select_shot(self, observation: Observation) -> Cell:
        """Bir sonraki atışın yapılacağı, daha önce ateş edilmemiş hücreyi döndürür."""

    def update(self, outcome: ShotOutcome, observation: Observation) -> None:
        """Atış sonucu geldikten sonra çağrılır (``observation`` zaten güncellenmiştir)."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r})"
