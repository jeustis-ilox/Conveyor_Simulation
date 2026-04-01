"""Entry point — initialises pygame and runs the main loop.

Usage
-----
    python main.py                   # random data source (default)
    python main.py --source serial   # use the vision-system serial source
    python main.py --port COM4       # override the serial port
"""

from __future__ import annotations

import argparse
import sys

import pygame

from src import config
from src.conveyor import draw
from src.simulation import Simulation
from src.data_source.random_source import RandomDataSource
from src.data_source.serial_source import SerialDataSource


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Conveyor Belt Simulation")
    parser.add_argument(
        "--source",
        choices=["random", "serial"],
        default="random",
        help="Data source: 'random' (default) or 'serial' (vision system)",
    )
    parser.add_argument(
        "--port",
        default=config.SERIAL_PORT,
        help=f"Serial port when --source=serial (default: {config.SERIAL_PORT})",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Select data source
    if args.source == "serial":
        source = SerialDataSource(port=args.port)
    else:
        source = RandomDataSource()

    sim = Simulation(source)

    # Pygame initialisation
    pygame.init()
    flags = pygame.RESIZABLE
    screen = pygame.display.set_mode(
        (config.WINDOW_WIDTH, config.WINDOW_HEIGHT), flags
    )
    pygame.display.set_caption(config.WINDOW_TITLE)
    clock = pygame.time.Clock()

    running = True
    while running:
        dt = clock.tick(config.FPS) / 1000.0  # seconds

        # ── Events ────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # ── Update ────────────────────────────────────────────────────────
        sim.update(dt)

        # ── Draw ──────────────────────────────────────────────────────────
        draw(
            screen,
            sim.packages,
            sim.source.name,
            sim.total_spawned,
            sim.total_damaged,
            sim.total_plastic,
        )
        pygame.display.flip()

    sim.close()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
