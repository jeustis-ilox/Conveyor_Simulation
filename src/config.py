# ---------------------------------------------------------------------------
# config.py — centralised simulation parameters
# Edit values here; no other file needs to change for a basic tune-up.
# ---------------------------------------------------------------------------

# ── Window ─────────────────────────────────────────────────────────────────
WINDOW_TITLE: str = "Conveyor Simulation"
WINDOW_WIDTH: int = 1400
WINDOW_HEIGHT: int = 640
FPS: int = 60

# ── Belt geometry ───────────────────────────────────────────────────────────
SCALE: float = 5.0              # pixels per centimetre
BELT_WIDTH_CM: float = 80.0     # physical belt width in centimetres (cross-belt direction)
BELT_HEIGHT: int = int(BELT_WIDTH_CM * SCALE)   # belt strip height in pixels (= 400)
BELT_Y_OFFSET: float = 0.18     # fraction of window height to the top of the belt

# ── Simulation dynamics ─────────────────────────────────────────────────────
PACKAGE_SPEED: float = 180.0    # pixels per second (constant for all packages)
SPAWN_INTERVAL: float = 1.0     # seconds between new packages (random mode)
MAX_PACKAGES: int = 15           # max simultaneously visible packages

# ── Package random distributions (centimetres) ─────────────────────────────
LENGTH_MEAN: float = 12.0
LENGTH_STD: float = 5.0
LENGTH_MIN: float = 5.0
LENGTH_MAX: float = 50.0

WIDTH_MEAN: float = 15.0
WIDTH_STD: float = 3.0
WIDTH_MIN: float = 5.0
WIDTH_MAX: float = 30.0

# ── Package cross-belt position distribution (centimetres from near belt edge) ──
CROSS_BELT_POS_MIN: float = 0.0             # minimum centre position (cm)
CROSS_BELT_POS_MAX: float = BELT_WIDTH_CM   # maximum centre position (cm)

# ── Package random flags ────────────────────────────────────────────────────
DAMAGED_PROB: float = 0.05
PLASTIC_PROB: float = 0.05
ORIENTATION_OPTIONS: list[float] = [0.0, 45.0, 90.0, 135.0]

# ── Serial / vision-system integration ─────────────────────────────────────
SERIAL_PORT: str = "COM3"
SERIAL_BAUD: int = 115200
SERIAL_TIMEOUT: float = 0.01    # non-blocking read timeout (seconds)

# ── Colours ─────────────────────────────────────────────────────────────────
COLOUR_BG = (25, 25, 35)
COLOUR_BELT = (70, 70, 70)
COLOUR_BELT_STRIPE = (90, 90, 90)
COLOUR_ROLLER = (50, 50, 50)
COLOUR_ROLLER_HIGHLIGHT = (120, 120, 120)
COLOUR_PACKAGE = (210, 180, 140)        # cardboard tan
COLOUR_PACKAGE_PLASTIC = (140, 190, 220)  # light blue for plastic
COLOUR_PACKAGE_BORDER = (160, 130, 90)
COLOUR_PACKAGE_DAMAGED_BORDER = (220, 50, 50)
COLOUR_HUD_BG = (15, 15, 25, 200)       # semi-transparent
COLOUR_HUD_TEXT = (220, 220, 220)
COLOUR_LABEL_ID = (40, 40, 40)

# ── Belt stripe animation ───────────────────────────────────────────────────
BELT_STRIPE_WIDTH: int = 6
BELT_STRIPE_GAP: int = 40
BELT_STRIPE_SPEED: float = 60.0   # pixels per second the stripes scroll
