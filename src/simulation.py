"""Simulation — owns the game clock, package list, and the data source."""

from __future__ import annotations

from . import config
from .package import Package
from .data_source.base import BaseDataSource
from .data_source.random_source import RandomDataSource


class Simulation:
    """Manages the overall simulation state.

    Responsibilities
    ----------------
    - Holds the list of active packages.
    - Advances each package position every frame.
    - Asks the data source for new packages at the right moment.
    - Discards packages that have scrolled off the right edge.
    - Exposes counters used by the HUD.
    """

    def __init__(self, source: BaseDataSource | None = None) -> None:
        self.source: BaseDataSource = source if source is not None else RandomDataSource()
        self.packages: list[Package] = []
        self._next_id: int = 1
        self.total_spawned: int = 0
        self.total_damaged: int = 0
        self.total_plastic: int = 0

    # ------------------------------------------------------------------
    # Per-frame update
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """Advance simulation by ``dt`` seconds."""
        # 1. Let the data source accumulate time / read serial data
        self.source.update(dt)

        # 2. Spawn a new package if one is ready and belt isn't full
        if len(self.packages) < config.MAX_PACKAGES:
            pkg = self.source.get_next_package(self._next_id)
            if pkg is not None:
                pkg.x = -_half_diag(pkg, config.SCALE)  # start just off left edge
                self.packages.append(pkg)
                self._next_id += 1
                self.total_spawned += 1
                if pkg.damaged:
                    self.total_damaged += 1
                if pkg.plastic:
                    self.total_plastic += 1

        # 3. Move all packages
        for pkg in self.packages:
            pkg.update(dt, config.PACKAGE_SPEED)

        # 4. Remove packages that have exited the right edge
        self.packages = [
            p for p in self.packages
            if not p.is_off_screen(config.WINDOW_WIDTH, config.SCALE)
        ]

    def close(self) -> None:
        self.source.close()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _half_diag(pkg: Package, scale: float) -> float:
    """Return half the diagonal of the package bounding box in pixels."""
    import math
    return math.hypot(pkg.length, pkg.width) * scale / 2
