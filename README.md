# Conveyor Simulation

A real-time desktop visualization of packages of various sizes moving left-to-right across a conveyor belt.  
Currently driven by random distributions; architected for future integration with a machine-vision system via serial port.

---

## Features

- Packages travel across the belt at constant speed
- Each package has independently sampled **length** and **width** (normal distributions)
- Each package has a **cross-belt position** (uniform distribution across the 80 cm belt width)
- **Orientation** is randomly selected from 0°, 45°, 90°, or 135°
- Boolean flags per package:
  - `damaged` — overlaid ⚠ warning icon, red border
  - `plastic` — blue tinted fill, ♻ icon
- Scrolling belt stripe animation for motion cues
- On-screen HUD showing totals: spawned, damaged, plastic, and active data source
- Resizable window

---

## Project Structure

```
Conveyor_Simulation/
├── SPEC.md                  # Full specification document
├── README.md
├── requirements.txt
├── main.py                  # Entry point
└── src/
    ├── config.py            # All tunable constants
    ├── package.py           # Package dataclass
    ├── conveyor.py          # pygame rendering
    ├── simulation.py        # Game clock and spawn/despawn logic
    └── data_source/
        ├── base.py          # Abstract DataSource interface
        ├── random_source.py # Random distribution source (current)
        └── serial_source.py # Serial/COM port source (future vision system)
```

---

## Requirements

- Python 3.10+
- See `requirements.txt` for packages (`pygame-ce`, `numpy`, `pyserial`)

---

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

---

## Running

```powershell
# Random mode (default)
.\.venv\Scripts\python main.py

# Vision-system serial mode (future)
.\.venv\Scripts\python main.py --source serial --port COM3
```

Press **Esc** or close the window to exit.

---

## Configuration

All simulation parameters are in `src/config.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `PACKAGE_SPEED` | `120` px/s | Belt speed |
| `SPAWN_INTERVAL` | `2.0` s | Time between new packages |
| `MAX_PACKAGES` | `8` | Max packages on belt at once |
| `BELT_WIDTH_CM` | `80.0` cm | Physical belt width (cross-belt direction) |
| `SCALE` | `5.0` px/cm | Rendering scale factor |
| `LENGTH_MEAN / STD` | `20 / 5` cm | Package length distribution |
| `WIDTH_MEAN / STD` | `15 / 3` cm | Package width distribution |
| `CROSS_BELT_POS_MIN/MAX` | `0 / 80` cm | Uniform distribution range for cross-belt position |
| `DAMAGED_PROB` | `0.10` | Probability a package is flagged damaged |
| `PLASTIC_PROB` | `0.30` | Probability a package uses plastic packaging |
| `SERIAL_PORT` | `COM3` | Port for future vision-system integration |
| `SERIAL_BAUD` | `115200` | Baud rate for vision-system serial connection |
| `FPS` | `60` | Target frame rate |

---

## Future Vision-System Integration

When a machine-vision system is available, switch to serial mode with `--source serial`.  
The vision system is expected to send one newline-delimited JSON message per detected package over a serial (COM) port.  
Provisional format:
```json
{"id": 42, "length": 18.5, "width": 12.3, "orientation": 90.0, "cross_belt_pos": 35.0, "damaged": false, "plastic": true}
```
Only `src/data_source/serial_source._parse_line()` needs updating once the final format is confirmed.  
If the serial port is unavailable at startup the application logs a warning and falls back to random mode automatically.

---

## Out of Scope (v0.1)

- 3-D rendering
- Per-package hover/detail panel
- Variable belt speed or encoder input
- Diverter arm / package rejection animation
- Barcode or label traceability fields
- Multi-lane belts

