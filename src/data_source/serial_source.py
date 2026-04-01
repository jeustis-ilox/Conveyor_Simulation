"""SerialDataSource — reads package data from a machine-vision system via serial port.

INTEGRATION STATUS: Stub / partially implemented.
──────────────────────────────────────────────────────────────────────────────
The vision-system message format is not yet finalised (see OQ-1 in SPEC.md).

PROVISIONAL format (newline-delimited JSON, one line per detected package):
    {"id": 42, "length": 18.5, "width": 12.3, "orientation": 90.0,
     "cross_belt_pos": 35.0, "damaged": false, "plastic": true}

  cross_belt_pos — distance in cm from the near belt edge to the package centre
                   in the cross-belt direction.  Range [0, BELT_WIDTH_CM].
                   Defaults to belt centre if omitted.

When the actual format is confirmed, only the ``_parse_line`` method below
needs to be updated.  All other code—the Simulation, Conveyor, Package class—
remains unchanged.
──────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations

import json
import logging
import warnings
from typing import TYPE_CHECKING

from ..package import Package
from .base import BaseDataSource
from .. import config

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


class SerialDataSource(BaseDataSource):
    """Reads newline-terminated JSON messages from a serial port.

    If the port cannot be opened at construction time a warning is logged and
    the source silently produces no packages (get_next_package always returns
    None).  The Simulation falls back to RandomDataSource automatically when
    this source is unavailable.
    """

    def __init__(
        self,
        port: str = config.SERIAL_PORT,
        baud: int = config.SERIAL_BAUD,
        timeout: float = config.SERIAL_TIMEOUT,
    ) -> None:
        self._port = port
        self._baud = baud
        self._timeout = timeout
        self._serial = None
        self._buffer: str = ""
        self._pending: Package | None = None

        try:
            import serial  # type: ignore[import]
            self._serial = serial.Serial(port, baud, timeout=timeout)
            logger.info("SerialDataSource: opened %s @ %d baud", port, baud)
        except Exception as exc:  # noqa: BLE001
            warnings.warn(
                f"SerialDataSource: could not open {port} — {exc}. "
                "No serial data will be produced.",
                stacklevel=2,
            )

    # ------------------------------------------------------------------
    # BaseDataSource implementation
    # ------------------------------------------------------------------

    @property
    def name(self) -> str:
        return f"SERIAL ({self._port})"

    def update(self, dt: float) -> None:  # noqa: ARG002
        """Read available bytes from the serial port and buffer complete lines."""
        if self._serial is None or not self._serial.is_open:
            return
        try:
            waiting = self._serial.in_waiting
            if waiting:
                raw = self._serial.read(waiting).decode("utf-8", errors="replace")
                self._buffer += raw
                # Process all complete lines in the buffer
                while "\n" in self._buffer:
                    line, self._buffer = self._buffer.split("\n", 1)
                    pkg = self._parse_line(line.strip())
                    if pkg is not None:
                        # Keep only the most recent unread package
                        self._pending = pkg
        except Exception as exc:  # noqa: BLE001
            logger.warning("SerialDataSource read error: %s", exc)

    def get_next_package(self, package_id: int) -> Package | None:
        """Return the most-recently received package, replacing its id."""
        if self._pending is None:
            return None
        pkg = self._pending
        self._pending = None
        pkg.id = package_id
        return pkg

    def close(self) -> None:
        if self._serial and self._serial.is_open:
            self._serial.close()
            logger.info("SerialDataSource: closed %s", self._port)

    # ------------------------------------------------------------------
    # Parsing — UPDATE THIS METHOD when the vision-system format is known
    # ------------------------------------------------------------------

    def _parse_line(self, line: str) -> Package | None:
        """Parse one message line from the vision system into a Package.

        Current implementation expects provisional JSON format (see module
        docstring).  Returns None if the line cannot be parsed.
        """
        if not line:
            return None
        try:
            data = json.loads(line)
            return Package(
                id=int(data.get("id", 0)),
                length=float(data["length"]),
                width=float(data["width"]),
                orientation=float(data.get("orientation", 0.0)),
                cross_belt_pos=float(data.get("cross_belt_pos", config.BELT_WIDTH_CM / 2)),
                damaged=bool(data.get("damaged", False)),
                plastic=bool(data.get("plastic", False)),
            )
        except (json.JSONDecodeError, KeyError, ValueError, TypeError) as exc:
            logger.warning("SerialDataSource: failed to parse line %r — %s", line, exc)
            return None
