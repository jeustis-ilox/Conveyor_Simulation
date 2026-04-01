"""Abstract base class for all data sources."""

from abc import ABC, abstractmethod
from ..package import Package


class BaseDataSource(ABC):
    """Interface that every data source must implement.

    Concrete implementations
    ------------------------
    RandomDataSource  — generates packages from parameterised random distributions
    SerialDataSource  — reads package data from a machine-vision system via serial port
    """

    @abstractmethod
    def update(self, dt: float) -> None:
        """Called every frame with the elapsed time since the last frame (seconds).

        Implementations should use this to accumulate time and decide whether a
        new package is ready.
        """

    @abstractmethod
    def get_next_package(self, package_id: int) -> "Package | None":
        """Return the next ready Package, or None if no package is available yet.

        Parameters
        ----------
        package_id:
            The ID to assign to the new package. Managed externally so IDs stay
            sequential regardless of which source is active.
        """

    @abstractmethod
    def close(self) -> None:
        """Release any held resources (open files, serial ports, etc.)."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name shown in the HUD (e.g. 'RANDOM' or 'SERIAL')."""
