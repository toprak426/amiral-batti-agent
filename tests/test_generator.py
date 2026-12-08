"""Rastgele tahta üretimi: kurallara uygunluk, tekrarlanabilirlik ve düzgün dağılım."""

import random
from collections import Counter

import pytest

from amiral_batti.board import Board, all_placements
from amiral_batti.config import CONFIGS
from amiral_batti.generator import board_seed, generate_board, generate_boards, random_placements


@pytest.mark.parametrize("name", list(CONFIGS))
def test_generated_boards_follow_rules(name):
    config = CONFIGS[name]
    for _, board in generate_boards(config, 200):
        assert board.size == config.size
        assert board.ship_lengths == config.ship_lengths
        assert len(board.ship_cells) == config.total_ship_cells   # çakışma yok
        Board(board.size, board.placements)                       # kurallar tekrar doğrulanır


@pytest.mark.parametrize("name", list(CONFIGS))
def test_same_seed_same_board(name):
    config = CONFIGS[name]
    first = [b.placements for _, b in generate_boards(config, 50, base_seed=123)]
    second = [b.placements for _, b in generate_boards(config, 50, base_seed=123)]
    assert first == second
    assert generate_board(config, seed="abc").placements == generate_board(config, seed="abc").placements


def test_different_seeds_give_different_boards():
    config = CONFIGS["10x10"]
    boards = {b.placements for _, b in generate_boards(config, 200)}
    assert len(boards) == 200
    other = [b.placements for _, b in generate_boards(config, 20, base_seed=7)]
    assert other != [b.placements for _, b in generate_boards(config, 20)]


def test_seed_format():
    assert board_seed(2026, CONFIGS["8x8"], 5) == "2026:8x8:5"


def test_uniform_single_ship():
    # 3x3 tahtada tek 2'lik gemi: 12 konumun her biri ~1/12 olasılıkla seçilmeli.
    rng = random.Random(1)
    counts = Counter(random_placements(3, [2], rng)[0] for _ in range(24_000))
    assert set(counts) == set(all_placements(3, 2))
    for value in counts.values():
        assert abs(value - 2000) < 200   # ~4.7 standart sapma


def test_uniform_over_fleets():
    # 3x3 tahtada [3, 2]: 36 geçerli filo yerleşiminin her biri eşit olasılıklı olmalı.
    rng = random.Random(2)
    counts = Counter(tuple(random_placements(3, [3, 2], rng)) for _ in range(36_000))
    assert len(counts) == 36
    for value in counts.values():
        assert abs(value - 1000) < 160   # ~5 standart sapma


# --------------------------------------------------------------------------- zor rakip (ek deney)
from amiral_batti.generator import (adversarial_placements, empty_board_probabilities,  # noqa: E402
                                    placement_score)


@pytest.mark.parametrize("name", ["6x6", "8x8"])
def test_adversarial_boards_follow_rules_and_are_reproducible(name):
    config = CONFIGS[name]
    for i in range(5):
        board = generate_board(config, seed=f"zor:{i}", placement="adversarial")
        assert len(board.ship_cells) == config.total_ship_cells
        Board(board.size, board.placements)
        again = generate_board(config, seed=f"zor:{i}", placement="adversarial")
        assert board.placements == again.placements


def test_adversarial_boards_hide_ships_in_low_probability_cells():
    config = CONFIGS["6x6"]
    grid = empty_board_probabilities(config.size, config.ship_lengths)
    rng_u, rng_a = random.Random(1), random.Random(1)
    uniform = [placement_score(random_placements(6, config.ship_lengths, rng_u), grid) for _ in range(30)]
    adversarial = [placement_score(adversarial_placements(6, config.ship_lengths, rng_a, candidates=50), grid)
                   for _ in range(30)]
    assert max(adversarial) < sum(uniform) / len(uniform)
