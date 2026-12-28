"""
CYD 2.4 (HW-950 / ESP32-024) Snap-Fit Flat Enclosure
All dimensions derived from caliper measurements in case_size.md.

Coordinate System (Front Landscape View: Right = USB-C, Left = LDR & RGB LED):
  X: 0.00 (PCB left / antenna edge) -> 73.95 (PCB right / USB-C edge)
  Y: 0.00 (PCB bottom / microSD, CN1, P3) -> 43.05 (PCB top / SW1, BOOT, RST)
  Z: -1.20 (PCB back surface) -> 0.00 (PCB front surface), +Z towards LCD viewer
"""

import os
from build123d import *

# ==============================================================================
# 1. Measured Hardware Dimensions (from case_size.md)
# ==============================================================================
PCB_W = 73.95
PCB_H = 43.05
PCB_T = 1.20

# Mounting holes (4 corners)
HOLE_DIA = 3.20
HOLE_INNER_X = (65.25 + 65.50) / 2.0  # 65.375 mm
HOLE_INNER_Y = 33.55
HOLE_PITCH_X = HOLE_INNER_X + HOLE_DIA  # 68.575 mm
HOLE_PITCH_Y = HOLE_INNER_Y + HOLE_DIA  # 36.750 mm
HOLE_X0 = (PCB_W - HOLE_PITCH_X) / 2.0  # 2.6875 mm
HOLE_X1 = PCB_W - HOLE_X0               # 71.2625 mm
HOLE_Y0 = (PCB_H - HOLE_PITCH_Y) / 2.0  # 3.150 mm
HOLE_Y1 = PCB_H - HOLE_Y0               # 39.900 mm

# Front: LCD module outer frame & active viewing window
LCD_W = 60.40
LCD_H = 42.46
LCD_T = 3.62
LCD_X0 = 8.00
LCD_X1 = LCD_X0 + LCD_W                 # 68.40 mm
LCD_Y1 = PCB_H - 0.20                   # 42.85 mm (0.20 mm from top)
LCD_Y0 = LCD_Y1 - LCD_H                 # 0.39 mm

VIEW_X0 = LCD_X0 + 2.34                 # 10.34 mm
VIEW_X1 = LCD_X1 - 6.67                 # 61.73 mm (width 51.39 mm)
VIEW_Y1 = LCD_Y1 - 2.58                 # 40.27 mm
VIEW_Y0 = LCD_Y0 + 2.66                 # 3.05 mm  (height 37.22 mm)

# Front: LDR (R21, top-left) & RGB LED (LED1, bottom-left)
LDR_X0 = 1.49
LDR_Y1 = PCB_H - 6.53                   # 36.52 mm
LDR_W_EST = 4.20
LDR_H_EST = 3.20

LED_X0 = 1.05
LED_Y0 = 6.31
LED_SIZE = 5.00                         # 5050 SMD RGB LED

# Back: max component height (2-pin JST connectors)
BACK_MAX_H = 4.81

# Right edge (X = PCB_W): USB-C & P1 (4-pin)
USBC_Y1 = PCB_H - 19.48                 # 23.57 mm
USBC_W = 8.94
USBC_Y0 = USBC_Y1 - USBC_W              # 14.63 mm
USBC_H = 3.20

P1_Y0 = USBC_Y1 + 4.17                  # 27.74 mm
P1_W = 7.05
P1_Y1 = P1_Y0 + P1_W                    # 34.79 mm

# Top edge (Y = PCB_H): RST, BOOT, SPK 2-pin, SW1, BAT 2-pin
RST_X0 = 12.33
BOOT_X0 = 15.92
BTN_W = 3.34
BTN_L = 4.22
BTN_Y1 = PCB_H - 1.13                   # 41.92 mm
BTN_Y0 = BTN_Y1 - BTN_L                 # 37.70 mm
BTN_BACK_H = 2.56                       # actuator surface from PCB back

BAT_X1 = PCB_W - 8.67                   # 65.28 mm
JST2_W = 4.38
BAT_X0 = BAT_X1 - JST2_W                # 60.90 mm

SW1_X1 = PCB_W - 17.34                  # 56.61 mm
SW1_W = 4.73
SW1_X0 = SW1_X1 - SW1_W                 # 51.88 mm
SW1_PROTRUDE = 0.40

SPK_X1 = PCB_W - 25.54                  # 48.41 mm
SPK_X0 = SPK_X1 - JST2_W                # 44.03 mm

# Bottom edge (Y = 0): CN1 (4-pin), P3 (4-pin), microSD (TF1)
CN1_X0 = 7.25
CN1_W = 7.04
CN1_X1 = CN1_X0 + CN1_W                 # 14.29 mm

P3_X0 = 19.23
P3_W = 7.07
P3_X1 = P3_X0 + P3_W                    # 26.30 mm

SD_X1 = PCB_W - 28.00                   # 45.95 mm
SD_W = 14.79
SD_X0 = SD_X1 - SD_W                    # 31.16 mm
SD_H = 1.95

# ==============================================================================
# 2. Enclosure Parametric Clearance & Wall Settings (FDM 0.4mm nozzle tuned)
# ==============================================================================
PCB_CLEAR_XY = 0.35                     # radial clearance around PCB perimeter
WALL_T = 2.65                           # side wall thickness (>=1.25mm per half-lap side!)
FLOOR_T = 1.80                          # back wall thickness
FRONT_FACE_Z = 5.45                     # front exterior surface (1.60mm bezel roof above LCD)
LCD_CEIL_Z = 3.85                       # +0.23mm clearance above resistive touch film!
SPLIT_Z = 0.20                          # seam plane between Back Shell and Front Bezel
BACK_CAVITY_Z = -PCB_T - BACK_MAX_H - 0.69  # -6.70 mm (0.69mm below tallest connector)
BACK_EXT_Z = BACK_CAVITY_Z - FLOOR_T    # -8.50 mm (total thickness = 13.95 mm)

CAV_X0 = -PCB_CLEAR_XY
CAV_X1 = PCB_W + PCB_CLEAR_XY
CAV_Y0 = -PCB_CLEAR_XY
CAV_Y1 = PCB_H + PCB_CLEAR_XY

EXT_X0 = CAV_X0 - WALL_T                # -2.75 mm
EXT_X1 = CAV_X1 + WALL_T                # 76.70 mm (total width 79.45 mm)
EXT_Y0 = CAV_Y0 - WALL_T                # -2.75 mm
EXT_Y1 = CAV_Y1 + WALL_T                # 45.80 mm (total height 48.55 mm)

CORNER_R_EXT = 3.20
CORNER_R_INT = 1.20


def box_bounds(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Solid:
    return Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def rbox_bounds(
    x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, r: float
) -> Solid:
    face = Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0) * RectangleRounded(x1 - x0, y1 - y0, r)
    return Pos(0, 0, z0) * extrude(face, amount=(z1 - z0))


def tapered_rbox(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    r: float,
    flare: float,
) -> Solid:
    f0 = (
        Plane.XY.offset(z0)
        * Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        * RectangleRounded(x1 - x0, y1 - y0, r)
    )
    f1 = (
        Plane.XY.offset(z1)
        * Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        * RectangleRounded(
            (x1 - x0) + 2.0 * flare, (y1 - y0) + 2.0 * flare, r + 0.5 * flare
        )
    )
    return loft([f0, f1])


def prism_xz_along_y(pts_xz: list[tuple[float, float]], y0: float, y1: float) -> Solid:
    # Local X = +X, Local Y = +Z at y = y0; explicit world dir=(0, 1, 0) ignores polygon winding!
    pl = Plane(origin=(0.0, y0, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, -1.0, 0.0))
    poly = pl * Polygon(*pts_xz, align=None)
    return extrude(poly, amount=(y1 - y0), dir=(0.0, 1.0, 0.0))


def prism_yz_along_x(pts_yz: list[tuple[float, float]], x0: float, x1: float) -> Solid:
    # Local X = +Y, Local Y = +Z at x = x0; explicit world dir=(1, 0, 0) ignores polygon winding!
    pl = Plane(origin=(x0, 0.0, 0.0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))
    poly = pl * Polygon(*pts_yz, align=None)
    return extrude(poly, amount=(x1 - x0), dir=(1.0, 0.0, 0.0))


# ==============================================================================
# 3. Build Back Shell (prints flat on Z = BACK_EXT_Z, zero supports)
# ==============================================================================
back_outer = rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, BACK_EXT_Z, SPLIT_Z, CORNER_R_EXT)
back_cavity = rbox_bounds(
    CAV_X0, CAV_X1, CAV_Y0, CAV_Y1, BACK_CAVITY_Z, SPLIT_Z + 1.0, CORNER_R_INT
)
back_shell = back_outer - back_cavity

# 4 corner PCB support bosses (top at z = -1.20) + Ø2.75mm locating pins (up to z = +0.60)
hole_centers = [
    (HOLE_X0, HOLE_Y0),
    (HOLE_X1, HOLE_Y0),
    (HOLE_X0, HOLE_Y1),
    (HOLE_X1, HOLE_Y1),
]
for hx, hy in hole_centers:
    # Base boss clamped to interior cavity
    boss = (
        Pos(hx, hy, (BACK_CAVITY_Z - PCB_T) / 2.0)
        * Cylinder(radius=2.55, height=(-PCB_T - BACK_CAVITY_Z))
    )
    boss_clipped = boss & rbox_bounds(
        CAV_X0, CAV_X1, CAV_Y0, CAV_Y1, BACK_CAVITY_Z, -PCB_T, CORNER_R_INT
    )
    # Tapered locating pin (Ø2.76mm -> Ø2.30mm tip at z = +0.55)
    pin_base = Pos(hx, hy, -PCB_T + 0.65) * Cylinder(radius=1.38, height=1.30)
    pin_tip = Pos(hx, hy, 0.10) * Cone(bottom_radius=1.38, top_radius=1.10, height=0.45)
    back_shell = back_shell + boss_clipped + pin_base + pin_tip

# Mid-span PCB edge support ledges at z = -1.20 (away from all connectors/components)
# Left edge ledge (under antenna margin) & Right-bottom ledge
ledge_left = box_bounds(CAV_X0, 0.55, 14.0, 29.0, BACK_CAVITY_Z, -PCB_T)
ledge_right = box_bounds(PCB_W - 0.55, CAV_X1, 6.2, 12.2, BACK_CAVITY_Z, -PCB_T)
back_shell = back_shell + ledge_left + ledge_right

# Internal guide collars around RST & BOOT buttons (stop at z = -4.25, button is at -3.76)
rst_cx = RST_X0 + BTN_W / 2.0   # 14.00 mm
boot_cx = BOOT_X0 + BTN_W / 2.0 # 17.59 mm
btn_cy = (BTN_Y0 + BTN_Y1) / 2.0  # 39.81 mm
btn_collar = box_bounds(
    rst_cx - 2.3, boot_cx + 2.3, btn_cy - 2.4, btn_cy + 2.4, BACK_CAVITY_Z, -4.25
)
back_shell = back_shell + btn_collar

# --- Side Port U-Channel Cutouts (all open to SPLIT_Z -> zero FDM bridges!) ---
cutouts = []

# Right wall: USB-C through-slot + outer cable-boot recess
cutouts.append(
    box_bounds(PCB_W - 2.0, EXT_X1 + 1.0, USBC_Y0 - 0.75, USBC_Y1 + 0.75, -5.05, SPLIT_Z + 0.5)
)
# Outer overmold relief pocket (1.35mm deep from exterior right wall)
cutouts.append(
    box_bounds(EXT_X1 - 1.35, EXT_X1 + 1.0, USBC_Y0 - 1.65, USBC_Y1 + 1.65, -5.95, SPLIT_Z + 0.5)
)

# Right wall: P1 (4-pin UART / 5V)
cutouts.append(
    box_bounds(PCB_W - 2.0, EXT_X1 + 1.0, P1_Y0 - 0.80, P1_Y1 + 0.80, -6.35, SPLIT_Z + 0.5)
)

# Top wall: BAT 2-pin, SW1 power switch (+ finger scoop), SPK 2-pin
cutouts.append(
    box_bounds(BAT_X0 - 0.80, BAT_X1 + 0.80, PCB_H - 2.0, EXT_Y1 + 1.0, -6.35, SPLIT_Z + 0.5)
)
cutouts.append(
    box_bounds(SW1_X0 - 1.10, SW1_X1 + 1.10, PCB_H - 2.0, EXT_Y1 + 1.0, -5.20, SPLIT_Z + 0.5)
)
# Finger scoop on outer half of SW1 slot
cutouts.append(
    box_bounds(SW1_X0 - 2.00, SW1_X1 + 2.00, EXT_Y1 - 1.10, EXT_Y1 + 1.0, -5.60, SPLIT_Z + 0.5)
)
cutouts.append(
    box_bounds(SPK_X0 - 0.80, SPK_X1 + 0.80, PCB_H - 2.0, EXT_Y1 + 1.0, -6.35, SPLIT_Z + 0.5)
)

# Bottom wall: CN1 (4-pin I2C), P3 (4-pin IO), microSD (TF1 + fingernail recess)
cutouts.append(
    box_bounds(CN1_X0 - 0.80, CN1_X1 + 0.80, EXT_Y0 - 1.0, 2.0, -6.35, SPLIT_Z + 0.5)
)
cutouts.append(
    box_bounds(P3_X0 - 0.80, P3_X1 + 0.80, EXT_Y0 - 1.0, 2.0, -6.35, SPLIT_Z + 0.5)
)
cutouts.append(
    box_bounds(SD_X0 + 0.30, SD_X1 - 0.30, EXT_Y0 - 1.0, 2.0, -3.75, SPLIT_Z + 0.5)
)
# Fingernail push/pull recess for microSD card
cutouts.append(
    box_bounds(SD_X0 + 2.20, SD_X1 - 2.20, EXT_Y0 - 1.0, EXT_Y0 + 1.25, -5.30, SPLIT_Z + 0.5)
)

# Back face: Separate stylus guide holes for RST & BOOT (conical entry on exterior)
for bx in (rst_cx, boot_cx):
    # Inner guide shaft (Ø2.40mm; pitch is 3.59mm -> 1.19mm solid rib between holes!)
    h_shaft = Pos(bx, btn_cy, (BACK_EXT_Z - 4.0) / 2.0) * Cylinder(
        radius=1.20, height=10.0
    )
    h_shaft = h_shaft & box_bounds(bx - 2, bx + 2, btn_cy - 2, btn_cy + 2, BACK_EXT_Z - 0.5, -4.0)
    # 45° outer stylus funnel (Ø3.30mm -> Ø2.40mm, extends 0.1mm past BACK_EXT_Z for clean cut)
    h_cone = Pos(bx, btn_cy, BACK_EXT_Z + 0.35) * Cone(
        bottom_radius=1.65, top_radius=1.20, height=0.90
    )
    cutouts.append(h_shaft)
    cutouts.append(h_cone)

for c in cutouts:
    back_shell = back_shell - c

# --- 4-Side Half-Lap Snap-Fit Pockets & 45° Snap Nubs on Back Shell ---
SNAP_Z_BOT = -2.35
SNAP_HALF_WALL = 1.28  # inner wall thickness >= 1.25mm (3+ nozzle perimeters!)

# 1) Left snap bay: Y in [15.0, 28.0]
back_shell = back_shell - box_bounds(
    EXT_X0 - 0.5, CAV_X0 - SNAP_HALF_WALL, 15.0, 28.0, SNAP_Z_BOT, SPLIT_Z + 0.5
)
x_in_L = CAV_X0 - SNAP_HALF_WALL  # -1.50
back_shell = back_shell + prism_xz_along_y(
    [
        (x_in_L + 0.05, -1.65),
        (x_in_L, -1.65),
        (x_in_L - 0.30, -1.35),
        (x_in_L - 0.30, -0.85),
        (x_in_L, -0.55),
        (x_in_L + 0.05, -0.55),
    ],
    16.2,
    26.8,
)

# 2) Right snap bay (below USB-C): Y in [2.2, 12.0]
back_shell = back_shell - box_bounds(
    CAV_X1 + SNAP_HALF_WALL, EXT_X1 + 0.5, 2.2, 12.0, SNAP_Z_BOT, SPLIT_Z + 0.5
)
x_in_R = CAV_X1 + SNAP_HALF_WALL  # 75.45
back_shell = back_shell + prism_xz_along_y(
    [
        (x_in_R - 0.05, -1.65),
        (x_in_R, -1.65),
        (x_in_R + 0.30, -1.35),
        (x_in_R + 0.30, -0.85),
        (x_in_R, -0.55),
        (x_in_R - 0.05, -0.55),
    ],
    3.4,
    10.8,
)

# 3) Top snap bay (between BOOT and SPK): X in [22.0, 36.0]
back_shell = back_shell - box_bounds(
    22.0, 36.0, CAV_Y1 + SNAP_HALF_WALL, EXT_Y1 + 0.5, SNAP_Z_BOT, SPLIT_Z + 0.5
)
y_in_T = CAV_Y1 + SNAP_HALF_WALL  # 44.55
back_shell = back_shell + prism_yz_along_x(
    [
        (y_in_T - 0.05, -1.65),
        (y_in_T, -1.65),
        (y_in_T + 0.30, -1.35),
        (y_in_T + 0.30, -0.85),
        (y_in_T, -0.55),
        (y_in_T - 0.05, -0.55),
    ],
    23.2,
    34.8,
)

# 4) Bottom snap bay (right of microSD): X in [51.0, 65.0]
back_shell = back_shell - box_bounds(
    51.0, 65.0, EXT_Y0 - 0.5, CAV_Y0 - SNAP_HALF_WALL, SNAP_Z_BOT, SPLIT_Z + 0.5
)
y_in_B = CAV_Y0 - SNAP_HALF_WALL  # -1.50
back_shell = back_shell + prism_yz_along_x(
    [
        (y_in_B + 0.05, -1.65),
        (y_in_B, -1.65),
        (y_in_B - 0.30, -1.35),
        (y_in_B - 0.30, -0.85),
        (y_in_B, -0.55),
        (y_in_B + 0.05, -0.55),
    ],
    52.2,
    63.8,
)

# Subtle fingernail pry slots at Left-bottom & Right-top seam (45° printable)
back_shell = back_shell - box_bounds(EXT_X0 - 0.5, EXT_X0 + 0.85, 5.0, 11.0, -0.55, SPLIT_Z + 0.1)
back_shell = back_shell - box_bounds(EXT_X1 - 0.85, EXT_X1 + 0.5, 36.8, 41.8, -0.55, SPLIT_Z + 0.1)


# ==============================================================================
# 4. Build Front Bezel (prints upside-down flat on Z = FRONT_FACE_Z, zero supports)
# ==============================================================================
front_bezel = rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, SPLIT_Z, FRONT_FACE_Z, CORNER_R_EXT)

# Carve interior LCD module pocket (up to LCD_CEIL_Z = +3.85mm -> +0.23mm touch film gap)
# Note: Y matches LCD_Y0-0.35 .. LCD_Y1+0.35 so top/bottom outer walls stay full thickness!
lcd_pocket = box_bounds(
    LCD_X0 - 0.35, LCD_X1 + 0.35, LCD_Y0 - 0.35, LCD_Y1 + 0.35, SPLIT_Z - 0.5, LCD_CEIL_Z
)
front_bezel = front_bezel - lcd_pocket

# Carve left margin component clearance pocket (leaving PCB clamp pad at Y in [14.0, 29.5])
# Upper-left pocket over R21 + top-left locating pin
front_bezel = front_bezel - box_bounds(
    CAV_X0, LCD_X0 - 0.2, 30.0, CAV_Y1, SPLIT_Z - 0.5, 2.20
)
# Lower-left pocket over LED1 + bottom-left locating pin
front_bezel = front_bezel - box_bounds(
    CAV_X0, LCD_X0 - 0.2, CAV_Y0, 13.5, SPLIT_Z - 0.5, 2.20
)

# Carve right margin clearance pockets (clearing top/bottom locating pins & USB-C front solder joints!)
# Top-right locating pin clearance
front_bezel = front_bezel - box_bounds(
    LCD_X1 + 0.2, CAV_X1, 36.2, CAV_Y1, SPLIT_Z - 0.5, 1.40
)
# Middle-right USB-C shield through-hole solder joint relief (Photo 2 right margin!)
front_bezel = front_bezel - box_bounds(
    LCD_X1 + 0.2, CAV_X1, 12.2, 26.8, SPLIT_Z - 0.5, 1.50
)
# Bottom-right locating pin clearance
front_bezel = front_bezel - box_bounds(
    LCD_X1 + 0.2, CAV_X1, CAV_Y0, 6.2, SPLIT_Z - 0.5, 1.40
)

# Add 3 downward PCB clamp pads from SPLIT_Z (+0.20) down to z = 0.00 (exact PCB front touch!)
clamp_left = box_bounds(0.8, 6.8, 14.5, 29.0, 0.00, SPLIT_Z + 0.2)
clamp_rt_top = box_bounds(69.2, 73.3, 27.5, 35.5, 0.00, SPLIT_Z + 0.2)
clamp_rt_bot = box_bounds(69.2, 73.3, 6.8, 11.6, 0.00, SPLIT_Z + 0.2)
front_bezel = front_bezel + clamp_left + clamp_rt_top + clamp_rt_bot

# --- Front Windows (0.95mm vertical land + 0.65mm 45° bevel -> >=1.25mm rim, zero feather edge!) ---
BEVEL_START_Z = FRONT_FACE_Z - 0.65  # 4.80 mm

# 1) Active LCD viewing window (+0.40mm margin around active window)
win_straight = rbox_bounds(
    VIEW_X0 - 0.40, VIEW_X1 + 0.40, VIEW_Y0 - 0.40, VIEW_Y1 + 0.40,
    LCD_CEIL_Z - 0.5, BEVEL_START_Z + 0.02, 1.0
)
win_bevel = tapered_rbox(
    VIEW_X0 - 0.40, VIEW_X1 + 0.40, VIEW_Y0 - 0.40, VIEW_Y1 + 0.40,
    BEVEL_START_Z, FRONT_FACE_Z + 0.02, 1.0, 0.67
)
front_bezel = front_bezel - win_straight - win_bevel

# 2) Top-left LDR (R21) window (vertical land + 45° outer flare)
ldr_x0, ldr_x1 = 1.00, 6.30
ldr_y0, ldr_y1 = LDR_Y1 - LDR_H_EST - 0.70, LDR_Y1 + 0.60  # [32.62, 37.12]
ldr_shaft = rbox_bounds(ldr_x0, ldr_x1, ldr_y0, ldr_y1, SPLIT_Z - 0.5, BEVEL_START_Z + 0.02, 1.1)
ldr_cone = tapered_rbox(ldr_x0, ldr_x1, ldr_y0, ldr_y1, BEVEL_START_Z, FRONT_FACE_Z + 0.02, 1.1, 0.67)
front_bezel = front_bezel - ldr_shaft - ldr_cone

# 3) Bottom-left RGB LED (LED1) window
led_wx0, led_wx1 = 0.75, 6.35
led_wy0, led_wy1 = LED_Y0 - 0.40, LED_Y0 + LED_SIZE + 0.40  # [5.91, 11.71]
led_shaft = rbox_bounds(led_wx0, led_wx1, led_wy0, led_wy1, SPLIT_Z - 0.5, BEVEL_START_Z + 0.02, 1.3)
led_cone = tapered_rbox(led_wx0, led_wx1, led_wy0, led_wy1, BEVEL_START_Z, FRONT_FACE_Z + 0.02, 1.3, 0.67)
front_bezel = front_bezel - led_shaft - led_cone

# --- 4 Flush Cantilever Snap-Fit Tabs extending from SPLIT_Z down to z = -2.15 ---
TAB_Z_BOT = -2.15
TAB_CLEAR = 0.08  # resting gap to Back Shell inner half-wall

# 1) Left snap tab: Y in [15.4, 27.6]
x_tab_in_L = x_in_L - TAB_CLEAR  # -1.58
tab_L = box_bounds(EXT_X0, x_tab_in_L, 15.4, 27.6, TAB_Z_BOT, SPLIT_Z + 0.4)
# Trim outer corners to match outer rounded boundary, cut 45° inner lead-in & snap groove
tab_L = tab_L & rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, TAB_Z_BOT - 0.5, SPLIT_Z + 0.5, CORNER_R_EXT)
tab_L = tab_L - prism_xz_along_y(
    [(x_tab_in_L + 0.1, TAB_Z_BOT - 0.1), (x_tab_in_L - 0.35, TAB_Z_BOT - 0.1), (x_tab_in_L + 0.1, TAB_Z_BOT + 0.35)],
    15.0, 28.0,
)
tab_L = tab_L - prism_xz_along_y(
    [
        (x_tab_in_L + 0.05, -1.73),
        (x_in_L - 0.38, -1.40),
        (x_in_L - 0.38, -0.77),
        (x_tab_in_L + 0.05, -0.44),
    ],
    15.0, 28.0,
)

# 2) Right snap tab: Y in [2.6, 11.6]
x_tab_in_R = x_in_R + TAB_CLEAR  # 75.53
tab_R = box_bounds(x_tab_in_R, EXT_X1, 2.6, 11.6, TAB_Z_BOT, SPLIT_Z + 0.4)
tab_R = tab_R & rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, TAB_Z_BOT - 0.5, SPLIT_Z + 0.5, CORNER_R_EXT)
tab_R = tab_R - prism_xz_along_y(
    [(x_tab_in_R - 0.1, TAB_Z_BOT - 0.1), (x_tab_in_R + 0.35, TAB_Z_BOT - 0.1), (x_tab_in_R - 0.1, TAB_Z_BOT + 0.35)],
    2.0, 12.2,
)
tab_R = tab_R - prism_xz_along_y(
    [
        (x_tab_in_R - 0.05, -1.73),
        (x_in_R + 0.38, -1.40),
        (x_in_R + 0.38, -0.77),
        (x_tab_in_R - 0.05, -0.44),
    ],
    2.0, 12.2,
)

# 3) Top snap tab: X in [22.4, 35.6]
y_tab_in_T = y_in_T + TAB_CLEAR  # 44.63
tab_T = box_bounds(22.4, 35.6, y_tab_in_T, EXT_Y1, TAB_Z_BOT, SPLIT_Z + 0.4)
tab_T = tab_T & rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, TAB_Z_BOT - 0.5, SPLIT_Z + 0.5, CORNER_R_EXT)
tab_T = tab_T - prism_yz_along_x(
    [(y_tab_in_T - 0.1, TAB_Z_BOT - 0.1), (y_tab_in_T + 0.35, TAB_Z_BOT - 0.1), (y_tab_in_T - 0.1, TAB_Z_BOT + 0.35)],
    22.0, 36.0,
)
tab_T = tab_T - prism_yz_along_x(
    [
        (y_tab_in_T - 0.05, -1.73),
        (y_in_T + 0.38, -1.40),
        (y_in_T + 0.38, -0.77),
        (y_tab_in_T - 0.05, -0.44),
    ],
    22.0, 36.0,
)

# 4) Bottom snap tab: X in [51.4, 64.6]
y_tab_in_B = y_in_B - TAB_CLEAR  # -1.58
tab_B = box_bounds(51.4, 64.6, EXT_Y0, y_tab_in_B, TAB_Z_BOT, SPLIT_Z + 0.4)
tab_B = tab_B & rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, TAB_Z_BOT - 0.5, SPLIT_Z + 0.5, CORNER_R_EXT)
tab_B = tab_B - prism_yz_along_x(
    [(y_tab_in_B + 0.1, TAB_Z_BOT - 0.1), (y_tab_in_B - 0.35, TAB_Z_BOT - 0.1), (y_tab_in_B + 0.1, TAB_Z_BOT + 0.35)],
    51.0, 65.0,
)
tab_B = tab_B - prism_yz_along_x(
    [
        (y_tab_in_B + 0.05, -1.73),
        (y_in_B - 0.38, -1.40),
        (y_in_B - 0.38, -0.77),
        (y_tab_in_B + 0.05, -0.44),
    ],
    51.0, 65.0,
)

front_bezel = front_bezel + tab_L + tab_R + tab_T + tab_B


# ==============================================================================
# 5. Build Reference CYD 2.4 Board Solid (for exact 3D fit & clearance audit!)
# ==============================================================================
pcb = box_bounds(0.0, PCB_W, 0.0, PCB_H, -PCB_T, 0.0)
for hx, hy in hole_centers:
    pcb = pcb - (Pos(hx, hy, -PCB_T / 2.0) * Cylinder(radius=HOLE_DIA / 2.0, height=PCB_T + 1.0))

lcd_mod = box_bounds(LCD_X0, LCD_X1, LCD_Y0, LCD_Y1, 0.0, LCD_T)
ldr_part = box_bounds(LDR_X0, LDR_X0 + LDR_W_EST, LDR_Y1 - LDR_H_EST, LDR_Y1, 0.0, 1.10)
led_part = box_bounds(LED_X0, LED_X0 + LED_SIZE, LED_Y0, LED_Y0 + LED_SIZE, 0.0, 1.60)

# Back components
usbc_part = box_bounds(PCB_W - 7.0, PCB_W + 1.45, USBC_Y0, USBC_Y1, -PCB_T - USBC_H, -PCB_T)
p1_part = box_bounds(PCB_W - 5.5, PCB_W, P1_Y0, P1_Y1, -PCB_T - BACK_MAX_H, -PCB_T)
bat_part = box_bounds(BAT_X0, BAT_X1, PCB_H - 5.5, PCB_H, -PCB_T - BACK_MAX_H, -PCB_T)
sw1_part = box_bounds(SW1_X0, SW1_X1, PCB_H - 3.2, PCB_H + SW1_PROTRUDE, -PCB_T - 2.5, -PCB_T)
spk_part = box_bounds(SPK_X0, SPK_X1, PCB_H - 5.5, PCB_H, -PCB_T - BACK_MAX_H, -PCB_T)
rst_part = box_bounds(RST_X0, RST_X0 + BTN_W, BTN_Y0, BTN_Y1, -PCB_T - BTN_BACK_H, -PCB_T)
boot_part = box_bounds(BOOT_X0, BOOT_X0 + BTN_W, BTN_Y0, BTN_Y1, -PCB_T - BTN_BACK_H, -PCB_T)
cn1_part = box_bounds(CN1_X0, CN1_X1, 0.0, 5.5, -PCB_T - BACK_MAX_H, -PCB_T)
p3_part = box_bounds(P3_X0, P3_X1, 0.0, 5.5, -PCB_T - BACK_MAX_H, -PCB_T)
sd_part = box_bounds(SD_X0, SD_X1, 0.0, 14.5, -PCB_T - SD_H, -PCB_T)
esp_mod = box_bounds(6.3, 24.5, 13.5, 31.5, -PCB_T - 3.1, -PCB_T)

board_ref = (
    pcb + lcd_mod + ldr_part + led_part
    + usbc_part + p1_part + bat_part + sw1_part + spk_part
    + rst_part + boot_part + cn1_part + p3_part + sd_part + esp_mod
)

# Clean single-solid unwrap helper
def as_solid(s) -> Solid:
    return s.solids()[0] if len(s.solids()) == 1 else s

back_shell_s = as_solid(back_shell)
front_bezel_s = as_solid(front_bezel)
board_ref_s = as_solid(board_ref)

back_shell_s.label = "back_shell"
back_shell_s.color = Color(0.45, 0.55, 0.68)

front_bezel_s.label = "front_bezel"
front_bezel_s.color = Color(0.78, 0.83, 0.88)

board_ref_s.label = "cyd24_board_ref"
board_ref_s.color = Color(0.95, 0.76, 0.18)

# ==============================================================================
# 6. Export Print-Ready STLs (oriented flat on Z = 0, zero supports!)
# ==============================================================================
out_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# Back shell: move bottom (BACK_EXT_Z) to Z = 0
back_print = Pos(0, 0, -BACK_EXT_Z) * back_shell_s
# Front bezel: flip 180° around X so flat front face (FRONT_FACE_Z) sits on Z = 0
front_print = Pos(0, PCB_H, FRONT_FACE_Z) * Rot(180, 0, 0) * front_bezel_s
# Combined 1-plate print layout (10mm spacing along Y)
plate_print = Compound(children=[back_print, Pos(0, EXT_Y1 - EXT_Y0 + 10.0, 0) * front_print])

export_stl(back_print, os.path.join(out_dir, "cyd24_back_shell.stl"))
export_stl(front_print, os.path.join(out_dir, "cyd24_front_bezel.stl"))
export_stl(plate_print, os.path.join(out_dir, "cyd24_print_plate.stl"))
export_step(plate_print, os.path.join(out_dir, "cyd24_print_plate.step"))
export_step(Compound(children=[back_shell_s, front_bezel_s]), os.path.join(out_dir, "cyd24_case_only.step"))

# Verify exported STLs are 100% watertight 2-manifolds for 3D printing slicers
import trimesh
for stl_name in ("cyd24_back_shell.stl", "cyd24_front_bezel.stl"):
    m = trimesh.load(os.path.join(out_dir, stl_name), force="mesh")
    assert m.is_watertight, f"{stl_name} is not watertight!"
    assert m.is_volume, f"{stl_name} is not a valid closed volume!"

# Exported multi-body assembly for GemCAD audit & 3D Viewport
part = Compound(children=[back_shell_s, front_bezel_s, board_ref_s])
