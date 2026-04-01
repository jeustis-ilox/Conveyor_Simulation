# Conveyor Belt Simulation — Specification

**Version:** 0.1  
**Date:** 2026-03-31  
**Status:** Draft

---

## 1. Overview

A real-time desktop visualization showing packages of various sizes moving left-to-right across a conveyor belt. The simulation is currently driven by parameterised random distributions; the architecture is designed so that a future integration with a machine-vision system (serial port, one message per detected package) can replace the random source with minimal code changes.

---

## 2. Goals

| # | Goal |
|---|------|
| G-1 | Render packages moving across a belt at constant speed in a resizable window. |
| G-2 | Each package exposes `length`, `width`, `orientation`, `damaged`, and `plastic` attributes. |
| G-3 | Current mode: `length` and `width` are sampled from configurable random distributions. |
| G-4 | Future mode: attributes are supplied by a machine-vision system via a serial (COM) port, one JSON message per detected package. |
| G-5 | Visual indicators (icons/symbols) distinguish damaged packages and plastic-packaged boxes. |
| G-6 | All simulation parameters are centralised in a single config file. |

---

## 3. Technology Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Python 3.10+ | Vision-system integrations are commonly Python-based |
| Rendering | **pygame-ce** | Real-time 2-D rendering, hardware-accelerated surface blitting, easy polygon/text drawing |
| Serial I/O | **pyserial** | Industry-standard Python serial library |
| Maths / distributions | **numpy** | Efficient normal-distribution sampling; easy to extend |

---

## 4. Project Structure

```
Conveyor_Simulation/
├── SPEC.md                  ← this file
├── README.md
├── requirements.txt
├── main.py                  ← entry point
└── src/
    ├── __init__.py
    ├── config.py            ← all tunable constants
    ├── package.py           ← Package dataclass
    ├── conveyor.py          ← belt rendering + package renderer
    ├── simulation.py        ← main loop / game clock
    └── data_source/
        ├── __init__.py
        ├── base.py          ← abstract DataSource interface
        ├── random_source.py ← random distribution source
        └── serial_source.py ← future vision-system serial source
```

---

## 5. Package Data Model

```
Package
├── id          : int      — auto-incrementing identifier
├── length      : float    — along-belt dimension, centimetres
├── width       : float    — cross-belt dimension, centimetres
├── orientation : float    — rotation angle on belt, degrees (0 = aligned with belt)
├── cross_belt_pos : float — distance from the near belt edge to the package centre,
│                            centimetres.  Range [0, BELT_WIDTH_CM].
├── damaged     : bool     — whether the package is flagged as damaged
├── plastic     : bool     — whether the package uses plastic outer packaging
└── x           : float    — current pixel x-position (internal, updated each frame)
```

### 5.1 Random Distributions (current mode)

| Parameter | Distribution | Parameters | Clamp |
|-----------|-------------|------------|-------|
| `length` | Normal | μ = 20 cm, σ = 5 cm | [5, 50] cm |
| `width` | Normal | μ = 15 cm, σ = 3 cm | [5, 30] cm |
| `orientation` | Uniform discrete | choices: 0°, 45°, 90°, 135° | — |
| `cross_belt_pos` | Uniform | [0, BELT_WIDTH_CM] | half-width margin from each edge |
| `damaged` | Bernoulli | p = 0.10 | — |
| `plastic` | Bernoulli | p = 0.30 | — |

All distribution parameters are overridable in `config.py`.

---

## 6. Data Source Interface

```
BaseDataSource  (abstract)
└── get_next_package(package_id: int) -> Package | None
         Returns the next package to be placed on the belt,
         or None if no package is ready yet.
```

### 6.1 RandomDataSource

- Spawns one package every `SPAWN_INTERVAL` seconds (configurable).  
- Samples parameters from the distributions in §5.1.  
- Suitable for demo, testing, and development.

### 6.2 SerialDataSource *(future integration)*

- Opens a COM port at a configurable baud rate.  
- Reads newline-delimited messages; each message represents one detected package.  
- **Provisional data format** (subject to change once the vision-system format is confirmed):

```json
{"id": 42, "length": 18.5, "width": 12.3, "orientation": 90.0, "cross_belt_pos": 35.0, "damaged": false, "plastic": true}
```

- The parser is isolated in `serial_source.py`; only this file needs to change if the vision system uses a different format (CSV, binary, etc.).  
- If the port is unavailable at startup, the application logs a warning and falls back to `RandomDataSource`.

---

## 7. Visual Design

### 7.1 Belt

| Element | Visual |
|---------|-|
| Belt surface | Dark grey horizontal strip (full window width) |
| Belt motion cues | Lighter-grey dashed lines scrolling right-to-left |
| Rollers | Small circles at left and right edges |

### 7.2 Packages

| Attribute | Visual treatment |
|-----------|-----------------|
| Base shape | Filled rectangle, rotated by `orientation` degrees |
| Package colour | Warm tan/cardboard colour `(210, 180, 140)` |
| Plastic packaging | Blue tinted fill `(140, 190, 220)` + ♻ icon |
| Damaged | Red warning icon ⚠ overlaid, border turns red |
| Both flags | Blue fill + both icons stacked |

### 7.3 HUD

A small status bar above the belt displays:
- Total packages spawned
- Damaged count
- Plastic count
- Active data source mode (RANDOM / SERIAL)

---

## 8. Configuration Reference (`config.py`)

| Constant | Default | Description |
|----------|---------|-------------|
| `WINDOW_TITLE` | `"Conveyor Simulation"` | Window title |
| `WINDOW_WIDTH` | `1400` | Initial window width (px), resizable |
| `WINDOW_HEIGHT` | `640` | Initial window height (px) |
| `SCALE` | `5.0` | Pixels per centimetre |
| `BELT_WIDTH_CM` | `80.0` | Physical belt width, centimetres (cross-belt direction) |
| `BELT_HEIGHT` | `400` | Belt strip height in pixels (= BELT_WIDTH_CM × SCALE) |
| `BELT_Y_OFFSET` | `0.18` | Fraction of window height to top of belt |
| `PACKAGE_SPEED` | `120` | Package speed (px/second) |
| `SPAWN_INTERVAL` | `2.0` | Seconds between new packages (RandomDataSource) |
| `MAX_PACKAGES` | `8` | Max packages visible simultaneously |
| `LENGTH_MEAN/STD/MIN/MAX` | `20/5/5/50` | Length distribution (cm) |
| `WIDTH_MEAN/STD/MIN/MAX` | `15/3/5/30` | Width distribution (cm) |
| `CROSS_BELT_POS_MIN/MAX` | `0 / BELT_WIDTH_CM` | Uniform cross-belt position range (cm) |
| `DAMAGED_PROB` | `0.10` | Probability a package is damaged |
| `PLASTIC_PROB` | `0.30` | Probability a package uses plastic packaging |
| `ORIENTATION_OPTIONS` | `[0, 45, 90, 135]` | Allowed rotation angles (degrees) |
| `SERIAL_PORT` | `"COM3"` | Serial port for vision system |
| `SERIAL_BAUD` | `115200` | Baud rate |
| `FPS` | `60` | Target frame rate |

---

## 9. Data Flow Diagram

```
┌────────────────────────┐        ┌──────────────────────┐
│   RandomDataSource     │        │   SerialDataSource   │
│  (numpy distributions) │        │   (COM port / JSON)  │
└──────────┬─────────────┘        └──────────┬───────────┘
           │                                  │
           └──────────────┬───────────────────┘
                          │  Package objects
                          ▼
                  ┌───────────────┐
                  │  Simulation   │  ← game clock, spawn/despawn
                  └──────┬────────┘
                          │  list[Package]
                          ▼
                  ┌───────────────┐
                  │   Conveyor    │  ← pygame rendering
                  └───────────────┘
```

---

## 10. Open Questions / Future Work

| # | Item | Status |
|---|------|--------|
| OQ-1 | Vision-system message format — `serial_source._parse_line()` to be updated once confirmed. | **Open — TBD** |
| OQ-2 | Vision-system COM port number and baud rate to be confirmed with hardware team. | **Open — TBD** |
| OQ-3 | Barcode / label field for traceability. | Decided: **out of scope** |
| OQ-4 | Per-package detail panel on hover or click. | Decided: **out of scope** |
| OQ-5 | Variable belt speed / encoder input. | Decided: **out of scope — constant speed** |
| OQ-6 | Diverter arm / package rejection animation. | Decided: **out of scope** |

---

## 11. Out of Scope (v0.1)

- 3-D rendering  
- Physical simulation (collisions, gravity)  
- Logging / data recording to file or database  
- Multi-lane belts  
