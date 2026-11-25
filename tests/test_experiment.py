"""Deney betiği ve metrikler."""

import pytest

from amiral_batti.config import CONFIG_6X6
from amiral_batti.experiment import (gap_closed, load_game_rows, paired_comparison, run_experiment,
                                     save_rows_csv, shots_by, summarize, summary_markdown, win_rate)


def test_experiment_is_reproducible_and_paired(tmp_path):
    agents = ["random", "hunt_target"]
    rows = run_experiment(CONFIG_6X6, agents, n_games=30, base_seed=5,
                          record_dir=tmp_path / "kayit", record_games=2)
    again = run_experiment(CONFIG_6X6, agents, n_games=30, base_seed=5)
    assert [r.shots for r in rows] == [r.shots for r in again]
    assert len(rows) == 60
    # İki ajan aynı tahtaları oynar.
    seeds = {a: [r.board_seed for r in rows if r.agent == a] for a in agents}
    assert seeds["random"] == seeds["hunt_target"]
    assert len(list((tmp_path / "kayit").glob("*.json"))) == 4

    path = save_rows_csv(rows, tmp_path / "oyunlar.csv")
    loaded = load_game_rows(path)
    assert [r.shots for r in loaded] == [r.shots for r in rows]

    summary = summarize(rows)
    assert {s.agent for s in summary} == set(agents)
    for s in summary:
        assert s.min <= s.p10 <= s.median <= s.p90 <= s.max
        assert s.games == 30
    table = summary_markdown(summary)
    assert table.count("\n") == 3 and "6x6" in table


def test_win_rate_properties():
    assert win_rate([10, 20], [10, 20]) == pytest.approx(0.5)
    assert win_rate([1, 2, 3], [4, 5]) == 1.0
    assert win_rate([4, 5], [1, 2, 3]) == 0.0
    a, b = [3, 5, 7, 7], [4, 7, 8]
    assert win_rate(a, b) + win_rate(b, a) == pytest.approx(1.0)
    # Elle: A'nın her değeri B'nin her değeriyle (4x3 = 12 çift) -> 3: 3 galibiyet, 5: 2, 7: (1 + 0.5) x 2
    assert win_rate(a, b) == pytest.approx((3 + 2 + 1.5 + 1.5) / 12)


def test_paired_comparison_and_gap():
    result = paired_comparison([10, 12, 15], [12, 12, 11])
    assert result["mean_saving"] == pytest.approx((2 + 0 - 4) / 3)
    assert result["a_better"] == pytest.approx(1 / 3) and result["tie"] == pytest.approx(1 / 3)
    assert gap_closed(baseline=60, method=45, oracle=40) == pytest.approx(0.75)
    with pytest.raises(ValueError):
        gap_closed(50, 45, 50)


def test_shots_by_orders_games():
    rows = run_experiment(CONFIG_6X6, ["hunt_target"], n_games=5)
    assert len(shots_by(rows, "6x6", "hunt_target")) == 5
