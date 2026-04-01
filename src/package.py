"""Package dataclass — the core data model for a single detected package."""

from dataclasses import dataclass, field


@dataclass
class Package:
    """Represents one package on the conveyor belt.

    Positional / physical attributes
    ---------------------------------
    id              : unique identifier (auto-assigned by the data source)
    length          : along-belt dimension in centimetres
    width           : cross-belt dimension in centimetres
    orientation     : rotation angle in degrees (0 = aligned with belt travel direction)
    cross_belt_pos  : distance in centimetres from the near (top) belt edge to the
                      package centre in the cross-belt direction.
                      Range: [0, BELT_WIDTH_CM]. 0 = near edge, BELT_WIDTH_CM = far edge.

    Classification flags
    --------------------
    damaged     : True if the vision system (or simulation) flags this package as damaged
    plastic     : True if the outer packaging material is plastic

    Runtime state (managed by Simulation)
    --------------------------------------
    x           : current pixel x-position of the package centre (updated each frame)
    """

    id: int
    length: float           # cm — along-belt
    width: float            # cm — cross-belt dimension
    orientation: float      # degrees
    cross_belt_pos: float   # cm — centre position across the belt width
    damaged: bool
    plastic: bool
    x: float = field(default=0.0, compare=False)

    def update(self, dt: float, speed: float) -> None:
        """Advance the package position by one frame."""
        self.x += speed * dt

    def is_off_screen(self, window_width: int, scale: float) -> bool:
        """Return True once the package has fully scrolled past the right edge."""
        # Use the diagonal as a conservative bounding estimate for rotated packages.
        import math
        half_diag = math.hypot(self.length, self.width) * scale / 2
        return self.x - half_diag > window_width
