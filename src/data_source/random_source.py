"""RandomDataSource — generates packages using configurable random distributions."""

import numpy as np

from ..package import Package
from .base import BaseDataSource
from .. import config


class RandomDataSource(BaseDataSource):
    """Spawns a new package every ``spawn_interval`` seconds.

    All physical parameters are drawn from the distributions defined in
    ``config.py``.  Override individual distribution parameters at construction
    time for testing purposes.
    """

    def __init__(
        self,
        spawn_interval: float = config.SPAWN_INTERVAL,
        length_mean: float = config.LENGTH_MEAN,
        length_std: float = config.LENGTH_STD,
        length_min: float = config.LENGTH_MIN,
        length_max: float = config.LENGTH_MAX,
        width_mean: float = config.WIDTH_MEAN,
        width_std: float = config.WIDTH_STD,
        width_min: float = config.WIDTH_MIN,
        width_max: float = config.WIDTH_MAX,
        damaged_prob: float = config.DAMAGED_PROB,
        plastic_prob: float = config.PLASTIC_PROB,
        orientation_options: list[float] | None = None,
        seed: int | None = None,
        cross_belt_pos_min: float = config.CROSS_BELT_POS_MIN,
        cross_belt_pos_max: float = config.CROSS_BELT_POS_MAX,
    ) -> None:
        self._spawn_interval = spawn_interval
        self._length_mean = length_mean
        self._length_std = length_std
        self._length_min = length_min
        self._length_max = length_max
        self._width_mean = width_mean
        self._width_std = width_std
        self._width_min = width_min
        self._width_max = width_max
        self._damaged_prob = damaged_prob
        self._plastic_prob = plastic_prob
        self._orientation_options: list[float] = (
            orientation_options if orientation_options is not None
            else list(config.ORIENTATION_OPTIONS)
        )
        self._cross_belt_pos_min = cross_belt_pos_min
        self._cross_belt_pos_max = cross_belt_pos_max
        self._rng = np.random.default_rng(seed)
        self._elapsed: float = 0.0
        self._ready: bool = False

    # ------------------------------------------------------------------
    # BaseDataSource implementation
    # ------------------------------------------------------------------

    @property
    def name(self) -> str:
        return "RANDOM"

    def update(self, dt: float) -> None:
        self._elapsed += dt
        if self._elapsed >= self._spawn_interval:
            self._elapsed -= self._spawn_interval
            self._ready = True

    def get_next_package(self, package_id: int) -> Package | None:
        if not self._ready:
            return None
        self._ready = False
        sampled_width = float(np.clip(
            self._rng.normal(self._width_mean, self._width_std),
            self._width_min,
            self._width_max,
        ))
        # Clamp cross-belt position so the package centre stays within the belt
        half_w = sampled_width / 2
        cb_min = max(self._cross_belt_pos_min, half_w)
        cb_max = min(self._cross_belt_pos_max, config.BELT_WIDTH_CM - half_w)
        if cb_min > cb_max:
            cb_min, cb_max = self._cross_belt_pos_min, self._cross_belt_pos_max
        return Package(
            id=package_id,
            length=float(np.clip(
                self._rng.normal(self._length_mean, self._length_std),
                self._length_min,
                self._length_max,
            )),
            width=sampled_width,
            orientation=float(self._rng.choice(self._orientation_options)),
            cross_belt_pos=float(self._rng.uniform(cb_min, cb_max)),
            damaged=bool(self._rng.random() < self._damaged_prob),
            plastic=bool(self._rng.random() < self._plastic_prob),
        )

    def close(self) -> None:
        pass  # Nothing to release
