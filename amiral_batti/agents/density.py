"""DataGenetics olasılık yoğunluğu ajanı (karşılaştırma için, kayıtlı adı ``datagenetics``).

Berry'nin (DataGenetics, 2011) "probability density" yöntemi. Her turda kalan her gemi için
tahtadaki bütün uygun konumlar **ayrı ayrı** sayılır ve her konumun kapladığı hücrelere puan
eklenir; en yüksek puanlı hücreye ateş edilir. Aktif isabet varsa yalnızca isabetten geçen konumlar
sayılır ve geçtiği her isabet için konuma büyük ağırlık (``HIT_WEIGHT``) verilir.

Bizim olasılıksal ajanımızdan farkı: gemiler birlikte çözülmez. İki geminin aynı hücreye düştüğü
(aslında imkânsız) birleşimler de sayılır; puan bir olasılık değil, göreli bir yoğunluktur. Hesap
ise çok ucuzdur (olasılıksal ajandan atış başına 30–90 kat hızlı; ``results/datagenetics_comparison.md``).

Projenin baseline'larından biri değildir; olasılıksal ajanın DataGenetics'in en iyi yöntemiyle
**aynı ortamda** karşılaştırılması için eklendi (``experiments/datagenetics_comparison.py``).
Hesap, olasılıksal ajanın son çare yöntemiyle (``ProbabilisticAgent._approx_map``) aynıdır.
"""

from __future__ import annotations

from ..csp import BattleshipCSP
from ..observation import Observation
from ..probability import ProbabilityMap
from .probabilistic import APPROX, ProbabilisticAgent


class DensityAgent(ProbabilisticAgent):
    """Her turda DataGenetics tarzı bağımsız gemi yoğunluğunun en yüksek olduğu hücreye ateş eder."""

    name = "datagenetics"

    def compute_map(self, observation: Observation) -> tuple[str, ProbabilityMap]:
        return APPROX, self._approx_map(BattleshipCSP.from_observation(observation))


__all__ = ["DensityAgent"]
