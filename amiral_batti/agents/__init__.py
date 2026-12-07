"""Ajanlar ve isimden ajan üretme yardımcıları."""

from __future__ import annotations

from typing import Callable

from .base import Agent
from .density import DensityAgent
from .hunt_target import HuntTargetAgent
from .oracle import OracleAgent
from .probabilistic import ProbabilisticAgent
from .random_agent import RandomAgent

AGENT_FACTORIES: dict[str, Callable[..., Agent]] = {
    "random": lambda seed=None: RandomAgent(seed),
    "hunt_target": lambda seed=None: HuntTargetAgent(seed),
    "hunt_target_parity": lambda seed=None: HuntTargetAgent(seed, parity=True),
    "hunt_target_plus": lambda seed=None: HuntTargetAgent(
        seed, parity=True, use_sunk_info=True, name="hunt_target_plus"),
    "probabilistic": lambda seed=None: ProbabilisticAgent(seed),
    "oracle": lambda seed=None: OracleAgent(seed),
    "datagenetics": lambda seed=None: DensityAgent(seed),
}

AGENT_DESCRIPTIONS: dict[str, str] = {
    "random": "Rastgele ajan (alt sınır)",
    "hunt_target": "Hunt-target (klasik, DataGenetics)",
    "hunt_target_parity": "Hunt-target + dama deseni (klasik)",
    "hunt_target_plus": "Hunt-target + dama deseni + batan gemi bilgisi",
    "probabilistic": "Olasılıksal ajan (CSP + hücre olasılığı)",
    "oracle": "Oracle (üst sınır: ilk isabette gemi açıklanır)",
    "datagenetics": "DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır)",
}

BASELINE_AGENTS = ("random", "hunt_target", "hunt_target_parity", "hunt_target_plus")
MAIN_AGENTS = ("probabilistic",)
"""Projenin ana yöntemi; baseline'larla aynı tahtalarda karşılaştırılır."""
REFERENCE_AGENTS = ("oracle",)
"""Üst sınır; ajan arayüzünün tek istisnası (gizli tahtadan bilgi alır)."""
ALL_AGENTS = BASELINE_AGENTS + MAIN_AGENTS + REFERENCE_AGENTS
"""Ana deneydeki ajanlar. ``datagenetics`` ayrı bir karşılaştırma deneyinde kullanılır
(``experiments/datagenetics_comparison.py``); demoda ve komut satırında da seçilebilir."""


def make_agent(name: str, seed: int | str | None = None) -> Agent:
    try:
        factory = AGENT_FACTORIES[name]
    except KeyError:
        raise ValueError(f"Bilinmeyen ajan: {name!r}. Seçenekler: {', '.join(AGENT_FACTORIES)}") from None
    return factory(seed)


__all__ = ["Agent", "RandomAgent", "HuntTargetAgent", "ProbabilisticAgent", "OracleAgent", "DensityAgent",
           "AGENT_FACTORIES", "AGENT_DESCRIPTIONS", "BASELINE_AGENTS", "MAIN_AGENTS",
           "REFERENCE_AGENTS", "ALL_AGENTS", "make_agent"]
