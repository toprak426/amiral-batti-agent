"""Kurallara uygun rastgele tahta üretimi (sabit tohumla tekrarlanabilir).

Yöntem: **reddetmeli örnekleme (rejection sampling).** Her gemi için tahtaya
sığan bütün konumlardan biri eşit olasılıkla seçilir; gemiler çakışırsa tahta
reddedilip baştan denenir. Böylece kurallara uygun *bütün* filo yerleşimleri
eşit olasılıkla üretilir (düzgün dağılım). Bu önemlidir, çünkü olasılıksal ajan
da her geçerli yerleşimi eşit olası kabul eder; tahta üretimi bu varsayımla
tutarlı olmalıdır. (Gemileri sırayla, her birini o an boş kalan konumlardan birine koymak ise
düzgün olmayan bir dağılım verir: önce konan büyük gemi, diğerlerine ne kadar yer bıraktığına
bakılmadan seçildiği için gemiler ortada daha sık olur. 10x10'da 40.000 tahtada ölçüldü: 5'lik
geminin bütünüyle kenarda olma oranı düzgün üretimde %23,9, sıralı yerleştirmede %20,1.)

Tekrarlanabilirlik: ``board_seed(taban_tohum, yapılandırma, i)`` her tahta için
``"2026:10x10:17"`` gibi bir metin tohumu üretir. Python'un ``random.Random``
sınıfı metin tohumlarını platformdan bağımsız biçimde işler; bu yüzden aynı
tohum her bilgisayarda aynı tahtayı verir.
"""

from __future__ import annotations

import random

from .board import Board, Cell, Placement, all_placements
from .config import GameConfig

DEFAULT_BASE_SEED = 2026


def board_seed(base_seed: int, config: GameConfig, index: int) -> str:
    """``index``. tahtanın tohumu, örn. ``'2026:6x6:0'``."""
    return f"{base_seed}:{config.name}:{index}"


def random_placements(size: int, ship_lengths, rng: random.Random,
                      max_attempts: int = 100_000) -> list[Placement]:
    """Çakışmayan, düzgün dağılımlı rastgele bir filo yerleşimi döndürür."""
    lengths = sorted(ship_lengths, reverse=True)
    options = [all_placements(size, length) for length in lengths]
    for _ in range(max_attempts):
        used: set[Cell] = set()
        chosen: list[Placement] = []
        for choices in options:
            placement = rng.choice(choices)
            cells = placement.cells
            if not used.isdisjoint(cells):
                break
            used.update(cells)
            chosen.append(placement)
        else:
            return chosen
    raise RuntimeError("Gemiler tahtaya yerleştirilemedi (tahta çok küçük olabilir).")


def sequential_placements(size: int, ship_lengths, rng: random.Random) -> list[Placement]:
    """Gemileri büyükten küçüğe sırayla, o an boş kalan konumlardan birine koyar (DÜZGÜN DEĞİL).

    Pek çok Amiral Battı programının kullandığı yöntem.
    Projede tahta üretimi için KULLANILMAZ; yalnızca DataGenetics karşılaştırmasında, tahta üretim
    yönteminin sonuca etkisini ölçmek için vardır (``experiments/datagenetics_comparison.py``).
    """
    used: set[Cell] = set()
    chosen: list[Placement] = []
    for length in sorted(ship_lengths, reverse=True):
        options = [p for p in all_placements(size, length) if used.isdisjoint(p.cells)]
        if not options:
            raise RuntimeError("Gemiler tahtaya yerleştirilemedi (tahta çok küçük olabilir).")
        placement = rng.choice(options)
        used.update(placement.cells)
        chosen.append(placement)
    return chosen


ADVERSARIAL_CANDIDATES = 100
"""Zor rakibin her tahta için değerlendirdiği düzgün aday yerleşim sayısı."""


def empty_board_probabilities(size: int, ship_lengths) -> list[list[float]]:
    """Olasılıksal ajanın boş tahta haritası (her hücrenin gemi olasılığı).

    6x6'da tam sayım, 8x8 ve 10x10'da 50.000 örnekli Monte Carlo; ajanın sabit tohumlu önbelleğinden
    gelir, bu yüzden her çağrıda ve her işlemde aynıdır.
    """
    from .agents.probabilistic import ProbabilisticAgent   # döngüsel içeri aktarmayı önler
    from .observation import Observation

    _, pmap = ProbabilisticAgent().compute_map(Observation(size, tuple(ship_lengths)))
    return pmap.grid()


def placement_score(placements, grid: list[list[float]]) -> float:
    """Gemi hücrelerinin boş tahta olasılıkları toplamı (düşük = ajan bu hücreleri geç arar)."""
    return sum(grid[r][c] for p in placements for (r, c) in p.cells)


def adversarial_placements(size: int, ship_lengths, rng: random.Random,
                           candidates: int = ADVERSARIAL_CANDIDATES) -> list[Placement]:
    """Olasılıksal ajanın zor bulacağı bir filo yerleşimi döndürür ("zor rakip", ek deney).

    ``candidates`` adet düzgün rastgele yerleşim çekilir ve gemi hücrelerinin boş tahta olasılıkları
    toplamı **en düşük** olan seçilir. Rakip ajanın önselini (her geçerli yerleşim eşit olası) bilir ve
    gemilerini ajanın en son bakacağı hücrelere, yani kenarlara ve köşelere kaydırır. Tahta yine
    kurallara uygundur ama artık düzgün dağılımlı değildir: ajanın varsayımı bilerek bozulur.
    """
    grid = empty_board_probabilities(size, ship_lengths)
    best, best_score = None, float("inf")
    for _ in range(candidates):
        placements = random_placements(size, ship_lengths, rng)
        score = placement_score(placements, grid)
        if score < best_score:
            best, best_score = placements, score
    return best


PLACEMENT_METHODS = {"uniform": random_placements, "sequential": sequential_placements,
                     "adversarial": adversarial_placements}
"""Tahta üretim yöntemleri: ``uniform`` (projenin yöntemi), ``sequential`` (yalnızca DataGenetics
karşılaştırması) ve ``adversarial`` (zor rakip ek deneyi)."""

PLACEMENT_LABELS = {"uniform": "düzgün", "sequential": "sıralı", "adversarial": "zor rakip"}


def generate_board(config: GameConfig, seed: int | str | None = None,
                   rng: random.Random | None = None, placement: str = "uniform") -> Board:
    """Tek bir rastgele tahta üretir. ``seed`` ya da ``rng`` verilebilir.

    ``placement``: ``PLACEMENT_METHODS`` anahtarı (varsayılan düzgün üretim).
    """
    if rng is None:
        rng = random.Random(seed)
    return Board(config.size, PLACEMENT_METHODS[placement](config.size, config.ship_lengths, rng))


def generate_boards(config: GameConfig, count: int, base_seed: int = DEFAULT_BASE_SEED,
                    start: int = 0) -> list[tuple[str, Board]]:
    """``count`` adet ``(tohum, tahta)`` çifti üretir. Aynı tohum -> aynı tahtalar."""
    boards = []
    for index in range(start, start + count):
        seed = board_seed(base_seed, config, index)
        boards.append((seed, generate_board(config, seed=seed)))
    return boards


def acceptance_rate(size: int, ship_lengths, samples: int = 200_000, seed: int = 0) -> float:
    """Bağımsız seçilen gemi konumlarının çakışmama oranı (yerleşim sayısı tahmini için)."""
    rng = random.Random(seed)
    options = [all_placements(size, length) for length in sorted(ship_lengths, reverse=True)]
    accepted = 0
    for _ in range(samples):
        used: set[Cell] = set()
        for choices in options:
            cells = rng.choice(choices).cells
            if not used.isdisjoint(cells):
                break
            used.update(cells)
        else:
            accepted += 1
    return accepted / samples
