"""Komut satırı arayüzü.

Örnekler::

    python -m amiral_batti play --config 6x6 --agent hunt_target --board-seed 7 --steps
    python -m amiral_batti play --config 6x6 --agent probabilistic --board-seed 7 --steps
    python -m amiral_batti play --config 10x10 --agent random --record kayitlar/oyun.json
    python -m amiral_batti replay kayitlar/oyun.json --step 12
    python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3
    python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3 F4 --sunk A1-A2
"""

from __future__ import annotations

import argparse
import sys

from .agents import AGENT_FACTORIES, make_agent
from .board import Placement, ShotOutcome, ShotResult, cell_to_label, label_to_cell
from .config import CONFIGS, get_config
from .csp import BacktrackingSolver, BattleshipCSP
from .game import GameSession
from .generator import generate_board
from .observation import Observation
from .probability import NoConsistentLayoutError, cell_probabilities
from .recording import GameRecord, GameReplayer
from .render import LEGEND, render_observation
from .utils import ensure_utf8_output


def cmd_play(args: argparse.Namespace) -> int:
    config = get_config(args.config)
    board = generate_board(config, seed=args.board_seed)
    session = GameSession(make_agent(args.agent), board, agent_seed=args.agent_seed)
    print(f"{config.name} tahta, ajan: {args.agent}, tahta tohumu: {args.board_seed}")
    print(f"Gemiler: {', '.join(p.label for p in board.placements)}\n")
    while not session.done:
        outcome = session.step()
        if args.steps:
            print(f"{session.shots:>3}. atış  {outcome.describe()}")
            print(render_observation(session.observation, board, last=outcome.cell), "\n")
    result = session.result()
    if not args.steps:
        print(render_observation(session.observation, board))
    print(f"\nOyun {result.shots} atışta bitti ({result.hits} isabet). "
          f"Ortalama karar süresi: {result.mean_time_ms:.4f} ms")
    print(LEGEND)
    if args.record:
        path = GameRecord.from_session(session, board_seed=args.board_seed, config=config.name).save(args.record)
        print(f"Kayıt: {path}")
    return 0


def cmd_replay(args: argparse.Namespace) -> int:
    replayer = GameReplayer(GameRecord.load(args.file))
    record = replayer.record
    print(f"Kayıt: {record.agent} ajanı, {record.board_size}x{record.board_size}, {len(replayer)} atış")
    steps = range(len(replayer) + 1) if args.all else [len(replayer) if args.step is None else args.step]
    for step in steps:
        outcome = replayer.outcome_at(step)
        title = "Başlangıç" if outcome is None else f"{step}. atış  {outcome.describe()}"
        print(f"\n{title}")
        print(replayer.render(step, show_ships=not args.hide_ships))
    print(f"\n{LEGEND}")
    return 0


def cmd_csp(args: argparse.Namespace) -> int:
    config = get_config(args.config)
    sunk = [Placement.from_label(text) for text in args.sunk]
    obs = Observation(config.size, config.ship_lengths)
    for label in args.miss:
        obs.apply(ShotOutcome(label_to_cell(label), ShotResult.MISS))
    sunk_cells = {c for p in sunk for c in p.cells}
    for label in args.hit:
        cell = label_to_cell(label)
        if cell not in sunk_cells:
            obs.apply(ShotOutcome(cell, ShotResult.HIT))
    for ship in sunk:  # batan geminin son hücresi BATTI, diğerleri İSABET olarak işlenir
        for cell in ship.cells[:-1]:
            if not obs.is_shot(cell):
                obs.apply(ShotOutcome(cell, ShotResult.HIT))
        obs.apply(ShotOutcome(ship.cells[-1], ShotResult.SUNK, ship))

    csp = BattleshipCSP.from_observation(obs)
    print(csp.describe())
    solver = BacktrackingSolver(csp)
    try:
        pmap = cell_probabilities(solver.solutions(), config.size)
    except NoConsistentLayoutError as error:
        print(f"\n{error}")
        return 1
    print(f"\nGözlemlerle tutarlı yerleşim sayısı: {pmap.total:,} "
          f"({solver.stats.nodes:,} düğüm, {solver.stats.elapsed_ms:.1f} ms)")
    print("\nHücre olasılıkları (ateş edilmiş hücreler sembolle gösterilir):")
    print(pmap.to_text(obs))
    best = pmap.most_likely_cells(exclude=obs.shot_cells)
    print(f"\nEn olası hücre(ler): {', '.join(cell_to_label(c) for c in best)} "
          f"(P = {pmap.probability(best[0]):.3f})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m amiral_batti",
                                     description="Amiral Battı: Olasılıksal Gemi Bulma Ajanı")
    sub = parser.add_subparsers(dest="command", required=True)

    play = sub.add_parser("play", help="bir ajanı rastgele bir tahtada oynat")
    play.add_argument("--config", default="6x6", choices=list(CONFIGS))
    play.add_argument("--agent", default="hunt_target", choices=list(AGENT_FACTORIES))
    play.add_argument("--board-seed", default="0", help="tahta tohumu (aynı tohum = aynı tahta)")
    play.add_argument("--agent-seed", default="0", help="ajan tohumu")
    play.add_argument("--steps", action="store_true", help="her atıştan sonra tahtayı göster")
    play.add_argument("--record", help="oyunu bu JSON dosyasına kaydet")
    play.set_defaults(func=cmd_play)

    replay = sub.add_parser("replay", help="kaydedilmiş bir oyunu tekrar oynat")
    replay.add_argument("file")
    replay.add_argument("--step", type=int, help="gösterilecek adım (varsayılan: son)")
    replay.add_argument("--all", action="store_true", help="bütün adımları göster")
    replay.add_argument("--hide-ships", action="store_true", help="gizli gemileri gösterme")
    replay.set_defaults(func=cmd_replay)

    csp = sub.add_parser("csp", help="bir gözlem için CSP'yi kur, çöz ve olasılıkları göster")
    csp.add_argument("--config", default="6x6", choices=list(CONFIGS))
    csp.add_argument("--hit", nargs="*", default=[], help="isabet hücreleri, örn. D4")
    csp.add_argument("--miss", nargs="*", default=[], help="ıskalanan hücreler, örn. C4 D3")
    csp.add_argument("--sunk", nargs="*", default=[], help="batan gemiler, örn. A1-A2")
    csp.set_defaults(func=cmd_csp)
    return parser


def main(argv: list[str] | None = None) -> int:
    ensure_utf8_output()
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
