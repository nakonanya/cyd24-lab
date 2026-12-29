"""
CYD 2.4 (HW-950 / ESP32-024) Snap-Fit Flat Enclosure Generator
Generates TWO variants from a single parametric source of truth:
  - cad/flat/         : Slim flat enclosure (no stylus holder)
  - cad/with_stylus/  : Flat enclosure with 2 support-free top-edge C-clips for Ø3.93x76mm stylus
                        (Front bezel is 100% interchangeable between both variants!)

Coordinate System (Front Landscape View: Right = USB-C, Left = LDR & RGB LED):
  X: 0.00 (PCB left / antenna edge) -> 73.95 (PCB right / USB-C edge)
  Y: 0.00 (PCB bottom / microSD, CN1, P3) -> 43.05 (PCB top / SW1, BOOT, RST)
  Z: -1.20 (PCB back surface) -> 0.00 (PCB front surface), +Z towards LCD viewer
"""

import math
import os
from build123d import *

# ==============================================================================
# 1. Measured Hardware Dimensions (from case_size.md + test-print verification)
# ==============================================================================
PCB_W = 73.95
PCB_H = 43.05
PCB_T = 1.20

# Mounting holes (4 corners)
HOLE_DIA = 3.20
HOLE_INNER_X = (65.25 + 65.50) / 2.0    # 65.375 mm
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
LCD_Y1 = PCB_H - 0.20                   # 42.85 mm
LCD_Y0 = LCD_Y1 - LCD_H                 # 0.39 mm

VIEW_X0 = LCD_X0 + 2.34                 # 10.34 mm
VIEW_X1 = LCD_X1 - 6.67                 # 61.73 mm (width 51.39 mm)
VIEW_Y1 = LCD_Y1 - 2.58                 # 40.27 mm
VIEW_Y0 = LCD_Y0 + 2.66                 # 3.05 mm  (height 37.22 mm)

# Front: LDR (R21, top-left) & RGB LED (LED1, bottom-left)
LDR_X0 = 1.49
LDR_Y1 = PCB_H - 6.53                   # 36.52 mm
LDR_W_EST = 3.32                        # vertical SMD CdS package (~3.3 x 4.5 mm)
LDR_H_EST = 4.50

LED_X0 = 1.05
LED_Y0 = 6.31
LED_SIZE = 5.00                         # 5050 SMD RGB LED

# Back: max component height (2-pin JST connectors)
BACK_MAX_H = 4.81

# Right edge (X = PCB_W): USB-C & P1 (4-pin, side-entry +X)
USBC_Y1 = PCB_H - 19.48                 # 23.57 mm
USBC_W = 8.94
USBC_Y0 = USBC_Y1 - USBC_W              # 14.63 mm
USBC_H = 3.20

P1_Y0 = USBC_Y1 + 4.17                  # 27.74 mm
P1_W = 7.05
P1_Y1 = P1_Y0 + P1_W                    # 34.79 mm

# Top edge (Y = PCB_H): SW1 (+Y), vertical back-entry 2-pin x2 (-Z), RST & BOOT (-Z)
RST_X0 = 12.33
BOOT_X0 = 15.92
BTN_W = 3.34
BTN_L = 4.22
BTN_Y1 = PCB_H - 1.13                   # 41.92 mm
BTN_Y0 = BTN_Y1 - BTN_L                 # 37.70 mm
BTN_BACK_H = 2.56

BAT_X1 = PCB_W - 8.67                   # 65.28 mm
JST2_W = 4.38
BAT_X0 = BAT_X1 - JST2_W                # 60.90 mm
JST2_DEPTH_Y = 4.70

SW1_SHIFT_X = 0.60                      # +0.60mm towards USB-C (+X) verified on print
SW1_X1 = (PCB_W - 17.34) + SW1_SHIFT_X  # 57.01 mm
SW1_W = 4.73
SW1_X0 = SW1_X1 - SW1_W                 # 52.28 mm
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

# Bundled Resistive Stylus
STYLUS_DIA = 3.93
STYLUS_LEN = 76.00

# ==============================================================================
# 2. Enclosure Clearances & Wall Settings (FDM 0.4mm nozzle tuned)
# ==============================================================================
PCB_CLEAR_XY = 0.55
WALL_T = 2.65
FLOOR_T = 1.80
LCD_CEIL_Z = 4.25
FRONT_FACE_Z = 5.85
SPLIT_Z = 0.30
BACK_CAVITY_Z = -PCB_T - BACK_MAX_H - 0.69  # -6.70 mm
BACK_EXT_Z = BACK_CAVITY_Z - FLOOR_T    # -8.50 mm

CAV_X0 = -PCB_CLEAR_XY                  # -0.55 mm
CAV_X1 = PCB_W + PCB_CLEAR_XY           # 74.50 mm
CAV_Y0 = -PCB_CLEAR_XY                  # -0.55 mm
CAV_Y1 = PCB_H + PCB_CLEAR_XY           # 43.60 mm

EXT_X0 = CAV_X0 - WALL_T                # -3.20 mm
EXT_X1 = CAV_X1 + WALL_T                # 77.15 mm (width 80.35 mm)
EXT_Y0 = CAV_Y0 - WALL_T                # -3.20 mm
EXT_Y1 = CAV_Y1 + WALL_T                # 46.25 mm (height 49.45 mm)

CORNER_R_EXT = 3.20
CORNER_R_INT = 0.30

PIN_BASE_R = 1.13                       # Ø2.26 mm
PIN_TIP_R = 0.88                        # Ø1.76 mm

# Stylus C-Clip parameters (attached to Back Shell Top Wall Y = EXT_Y1, Z <= +0.25)
CLIP_BORE_R = 2.08                      # Ø4.16 mm bore for Ø3.93 mm stylus
CLIP_JAW_T = 1.50                       # 1.50 mm sturdy compliant C-jaw
CLIP_OUTER_R = CLIP_BORE_R + CLIP_JAW_T # 3.58 mm
CLIP_YC = EXT_Y1 + 0.90 + CLIP_BORE_R   # 49.23 mm
CLIP_ZC = -1.85                         # stylus center Z
CLIP_Z_TOP = SPLIT_Z - 0.05             # +0.25 mm (0.05mm below Front Bezel seam!)
CLIP_HALF_THROAT = 1.68                 # 3.36 mm snap throat (~36° max overhang < 45°!)
CLIP_SPANS_X = [
    (8.50, 18.00),                      # Left C-clip (avoids corner radius & Top snap bay [22,36])
    (60.20, 68.20),                     # Right C-clip (avoids SW1 scoop [50.38,59.31] & corner radius)
]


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
    pl = Plane(origin=(0.0, y0, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, -1.0, 0.0))
    poly = pl * Polygon(*pts_xz, align=None)
    return extrude(poly, amount=(y1 - y0), dir=(0.0, 1.0, 0.0))


def prism_yz_along_x(pts_yz: list[tuple[float, float]], x0: float, x1: float) -> Solid:
    pl = Plane(origin=(x0, 0.0, 0.0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))
    poly = pl * Polygon(*pts_yz, align=None)
    return extrude(poly, amount=(x1 - x0), dir=(1.0, 0.0, 0.0))


def build_stylus_clip(x0: float, x1: float) -> Solid:
    """Support-free top-wall C-clip with 45° bed-anchored gusset and upward V-funnel snap mouth."""
    cx = (x0 + x1) / 2.0
    w = x1 - x0

    # Outer cylinder + 45° tangent gusset anchored right to build plate Z = BACK_EXT_Z
    outer_cyl = Pos(cx, CLIP_YC, CLIP_ZC) * Rot(0, 90, 0) * Cylinder(
        radius=CLIP_OUTER_R, height=w
    )
    s45 = math.sqrt(0.5)
    yt = CLIP_YC + CLIP_OUTER_R * s45       # 45° lower-outer tangent Y
    zt = CLIP_ZC - CLIP_OUTER_R * s45       # 45° lower-outer tangent Z
    y_bed = yt - (zt - BACK_EXT_Z)          # exact 45° intersection with Z = BACK_EXT_Z!

    gusset = prism_yz_along_x(
        [
            (EXT_Y1 - 0.60, BACK_EXT_Z),
            (y_bed, BACK_EXT_Z),
            (yt, zt),
            (CLIP_YC, CLIP_ZC),
            (CLIP_YC, CLIP_Z_TOP),
            (EXT_Y1 - 0.60, CLIP_Z_TOP),
        ],
        x0,
        x1,
    )
    body = (outer_cyl + gusset) & box_bounds(
        x0 - 0.5, x1 + 0.5, EXT_Y1 - 0.60, CLIP_YC + CLIP_OUTER_R + 1.0, BACK_EXT_Z, CLIP_Z_TOP
    )

    # Subtract Ø4.16mm circular cradle + 3.36mm snap throat + flared V-entry mouth
    bore = Pos(cx, CLIP_YC, CLIP_ZC) * Rot(0, 90, 0) * Cylinder(
        radius=CLIP_BORE_R, height=w + 1.0
    )
    z_throat = CLIP_ZC + math.sqrt(CLIP_BORE_R**2 - CLIP_HALF_THROAT**2)  # -0.624 mm
    half_top = CLIP_HALF_THROAT + 0.42      # 2.10mm (4.20mm wide funnel, >=0.82mm jaw tip!)
    mouth = prism_yz_along_x(
        [
            (CLIP_YC - CLIP_HALF_THROAT, CLIP_ZC),
            (CLIP_YC + CLIP_HALF_THROAT, CLIP_ZC),
            (CLIP_YC + CLIP_HALF_THROAT, z_throat),
            (CLIP_YC + half_top, CLIP_Z_TOP + 0.15),
            (CLIP_YC - half_top, CLIP_Z_TOP + 0.15),
            (CLIP_YC - CLIP_HALF_THROAT, z_throat),
        ],
        x0 - 0.5,
        x1 + 0.5,
    )
    return body - bore - mouth


def as_solid(s) -> Solid:
    sols = s.solids()
    assert len(sols) == 1, f"Expected 1 solid, got {len(sols)}"
    return sols[0]


# ==============================================================================
# 3. Build Base Back Shell, Front Bezel, Board Reference & Stylus Reference
# ==============================================================================
def build_base_back_shell() -> Solid:
    back_outer = rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, BACK_EXT_Z, SPLIT_Z, CORNER_R_EXT)
    back_cavity = rbox_bounds(
        CAV_X0, CAV_X1, CAV_Y0, CAV_Y1, BACK_CAVITY_Z, SPLIT_Z + 1.0, CORNER_R_INT
    )
    back_shell = back_outer - back_cavity

    hole_centers = [
        (HOLE_X0, HOLE_Y0),
        (HOLE_X1, HOLE_Y0),
        (HOLE_X0, HOLE_Y1),
        (HOLE_X1, HOLE_Y1),
    ]
    for hx, hy in hole_centers:
        boss = (
            Pos(hx, hy, (BACK_CAVITY_Z - PCB_T) / 2.0)
            * Cylinder(radius=2.60, height=(-PCB_T - BACK_CAVITY_Z))
        )
        boss_clipped = boss & rbox_bounds(
            CAV_X0, CAV_X1, CAV_Y0, CAV_Y1, BACK_CAVITY_Z, -PCB_T, CORNER_R_INT
        )
        pin_base = Pos(hx, hy, -PCB_T + 0.50) * Cylinder(radius=PIN_BASE_R, height=1.00)
        pin_tip = Pos(hx, hy, 0.00) * Cone(bottom_radius=PIN_BASE_R, top_radius=PIN_TIP_R, height=0.40)
        back_shell = back_shell + boss_clipped + pin_base + pin_tip

    ledge_left = box_bounds(CAV_X0, 0.50, 14.0, 29.0, BACK_CAVITY_Z, -PCB_T)
    ledge_right = box_bounds(PCB_W - 0.50, CAV_X1, 6.2, 12.2, BACK_CAVITY_Z, -PCB_T)
    back_shell = back_shell + ledge_left + ledge_right

    cutouts = [
        # Right wall: USB-C + P1
        box_bounds(PCB_W - 2.0, EXT_X1 + 1.0, USBC_Y0 - 0.75, USBC_Y1 + 0.75, -5.05, SPLIT_Z + 0.5),
        box_bounds(EXT_X1 - 1.45, EXT_X1 + 1.0, USBC_Y0 - 1.65, USBC_Y1 + 1.65, -5.95, SPLIT_Z + 0.5),
        box_bounds(PCB_W - 2.0, EXT_X1 + 1.0, P1_Y0 - 0.80, P1_Y1 + 0.80, -6.35, SPLIT_Z + 0.5),
        # Top wall: SW1 only
        box_bounds(SW1_X0 - 1.10, SW1_X1 + 1.10, PCB_H - 2.0, EXT_Y1 + 1.0, -5.20, SPLIT_Z + 0.5),
        box_bounds(SW1_X0 - 2.10, SW1_X1 + 2.10, EXT_Y1 - 1.20, EXT_Y1 + 1.0, -5.60, SPLIT_Z + 0.5),
        # Bottom wall: CN1, P3, microSD + fingernail recess
        box_bounds(6.45, 15.44, EXT_Y0 - 1.0, 2.0, -6.35, SPLIT_Z + 0.5),
        box_bounds(18.78, 27.55, EXT_Y0 - 1.0, 2.0, -6.35, SPLIT_Z + 0.5),
        box_bounds(32.40, 48.10, EXT_Y0 - 1.0, 2.0, -3.85, SPLIT_Z + 0.5),
        box_bounds(33.30, 47.80, EXT_Y0 - 1.0, EXT_Y0 + 1.35, -5.40, SPLIT_Z + 0.5),
    ]

    # Back face (-Z): Vertical 2-pin connectors (BAT & SPK)
    for jx0, jx1 in ((BAT_X0, BAT_X1), (SPK_X0, SPK_X1)):
        bx0, bx1 = jx0 - 0.75, jx1 + 0.75
        by0, by1 = 37.50, CAV_Y1 - 0.05
        cutouts.append(rbox_bounds(bx0, bx1, by0, by1, BACK_EXT_Z + 0.55, BACK_CAVITY_Z + 0.5, 0.7))
        cutouts.append(tapered_rbox(bx0, bx1, by0, by1, BACK_EXT_Z + 0.60, BACK_EXT_Z - 0.05, 0.7, 0.65))

    # Back face (-Z): BOOT & RST stadium window
    btn_wx0, btn_wx1 = 11.20, 20.60
    btn_wy0, btn_wy1 = 38.00, 43.50
    cutouts.append(rbox_bounds(btn_wx0, btn_wx1, btn_wy0, btn_wy1, BACK_EXT_Z + 0.55, BACK_CAVITY_Z + 0.5, 2.1))
    cutouts.append(tapered_rbox(btn_wx0, btn_wx1, btn_wy0, btn_wy1, BACK_EXT_Z + 0.60, BACK_EXT_Z - 0.05, 2.1, 0.65))

    for c in cutouts:
        back_shell = back_shell - c

    # 4-side snap-fit bays & nubs
    snap_z_bot = -2.35
    snap_half = 1.28

    x_in_L = CAV_X0 - snap_half
    back_shell = back_shell - box_bounds(EXT_X0 - 0.5, x_in_L, 15.0, 28.0, snap_z_bot, SPLIT_Z + 0.5)
    back_shell = back_shell + prism_xz_along_y(
        [(x_in_L + 0.05, -1.65), (x_in_L, -1.65), (x_in_L - 0.30, -1.35), (x_in_L - 0.30, -0.85), (x_in_L, -0.55), (x_in_L + 0.05, -0.55)],
        16.2, 26.8,
    )

    x_in_R = CAV_X1 + snap_half
    back_shell = back_shell - box_bounds(x_in_R, EXT_X1 + 0.5, 2.2, 12.0, snap_z_bot, SPLIT_Z + 0.5)
    back_shell = back_shell + prism_xz_along_y(
        [(x_in_R - 0.05, -1.65), (x_in_R, -1.65), (x_in_R + 0.30, -1.35), (x_in_R + 0.30, -0.85), (x_in_R, -0.55), (x_in_R - 0.05, -0.55)],
        3.4, 10.8,
    )

    y_in_T = CAV_Y1 + snap_half
    back_shell = back_shell - box_bounds(22.0, 36.0, y_in_T, EXT_Y1 + 0.5, snap_z_bot, SPLIT_Z + 0.5)
    back_shell = back_shell + prism_yz_along_x(
        [(y_in_T - 0.05, -1.65), (y_in_T, -1.65), (y_in_T + 0.30, -1.35), (y_in_T + 0.30, -0.85), (y_in_T, -0.55), (y_in_T - 0.05, -0.55)],
        23.2, 34.8,
    )

    y_in_B = CAV_Y0 - snap_half
    back_shell = back_shell - box_bounds(52.2, 66.2, EXT_Y0 - 0.5, y_in_B, snap_z_bot, SPLIT_Z + 0.5)
    back_shell = back_shell + prism_yz_along_x(
        [(y_in_B + 0.05, -1.65), (y_in_B, -1.65), (y_in_B - 0.30, -1.35), (y_in_B - 0.30, -0.85), (y_in_B, -0.55), (y_in_B + 0.05, -0.55)],
        53.4, 65.0,
    )

    # Seam pry notches
    back_shell = back_shell - box_bounds(EXT_X0 - 0.5, EXT_X0 + 0.90, 5.0, 11.0, -0.50, SPLIT_Z + 0.1)
    back_shell = back_shell - box_bounds(EXT_X1 - 0.90, EXT_X1 + 0.5, 36.8, 41.8, -0.50, SPLIT_Z + 0.1)

    return as_solid(back_shell)


def build_front_bezel() -> Solid:
    front_bezel = rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, SPLIT_Z, FRONT_FACE_Z, CORNER_R_EXT)

    lcd_pocket = box_bounds(LCD_X0 - 0.60, LCD_X1 + 0.90, CAV_Y0, CAV_Y1, SPLIT_Z - 0.5, LCD_CEIL_Z)
    front_bezel = front_bezel - lcd_pocket

    front_bezel = front_bezel - box_bounds(CAV_X0, LCD_X0 - 0.4, 29.8, CAV_Y1, SPLIT_Z - 0.5, 2.40)
    front_bezel = front_bezel - box_bounds(CAV_X0, LCD_X0 - 0.4, CAV_Y0, 13.5, SPLIT_Z - 0.5, 2.40)

    front_bezel = front_bezel - box_bounds(LCD_X1 + 0.7, CAV_X1, 36.0, CAV_Y1, SPLIT_Z - 0.5, 1.60)
    front_bezel = front_bezel - box_bounds(LCD_X1 + 0.7, CAV_X1, 12.0, 27.0, SPLIT_Z - 0.5, 1.60)
    front_bezel = front_bezel - box_bounds(LCD_X1 + 0.7, CAV_X1, CAV_Y0, 6.5, SPLIT_Z - 0.5, 1.60)

    bevel_z = FRONT_FACE_Z - 0.65

    # Main LCD window
    win_x0, win_x1 = VIEW_X0 - 0.90, VIEW_X1 + 0.40
    win_y0, win_y1 = VIEW_Y0 - 0.40, VIEW_Y1 + 0.40
    front_bezel = (
        front_bezel
        - rbox_bounds(win_x0, win_x1, win_y0, win_y1, LCD_CEIL_Z - 0.5, bevel_z + 0.02, 1.0)
        - tapered_rbox(win_x0, win_x1, win_y0, win_y1, bevel_z, FRONT_FACE_Z + 0.02, 1.0, 0.67)
    )

    # Top-left LDR (R21) window
    ldr_x0, ldr_x1 = 0.65, 5.65
    ldr_y0, ldr_y1 = 31.72, 36.92
    front_bezel = (
        front_bezel
        - rbox_bounds(ldr_x0, ldr_x1, ldr_y0, ldr_y1, SPLIT_Z - 0.5, bevel_z + 0.02, 1.1)
        - tapered_rbox(ldr_x0, ldr_x1, ldr_y0, ldr_y1, bevel_z, FRONT_FACE_Z + 0.02, 1.1, 0.67)
    )

    # Bottom-left RGB LED (LED1) window
    led_wx0, led_wx1 = 0.75, 6.35
    led_wy0, led_wy1 = LED_Y0 - 0.40, LED_Y0 + LED_SIZE + 0.40
    front_bezel = (
        front_bezel
        - rbox_bounds(led_wx0, led_wx1, led_wy0, led_wy1, SPLIT_Z - 0.5, bevel_z + 0.02, 1.3)
        - tapered_rbox(led_wx0, led_wx1, led_wy0, led_wy1, bevel_z, FRONT_FACE_Z + 0.02, 1.3, 0.67)
    )

    # 4 Snap-fit tabs
    tab_z_bot = -2.15
    tab_clear = 0.08
    snap_half = 1.28
    x_in_L = CAV_X0 - snap_half
    x_in_R = CAV_X1 + snap_half
    y_in_T = CAV_Y1 + snap_half
    y_in_B = CAV_Y0 - snap_half
    outer_clip = rbox_bounds(EXT_X0, EXT_X1, EXT_Y0, EXT_Y1, tab_z_bot - 0.5, SPLIT_Z + 0.5, CORNER_R_EXT)

    x_tab_L = x_in_L - tab_clear
    tab_L = (box_bounds(EXT_X0, x_tab_L, 15.4, 27.6, tab_z_bot, SPLIT_Z + 0.4) & outer_clip)
    tab_L = tab_L - prism_xz_along_y([(x_tab_L + 0.1, tab_z_bot - 0.1), (x_tab_L - 0.35, tab_z_bot - 0.1), (x_tab_L + 0.1, tab_z_bot + 0.35)], 15.0, 28.0)
    tab_L = tab_L - prism_xz_along_y([(x_tab_L + 0.05, -1.73), (x_in_L - 0.38, -1.40), (x_in_L - 0.38, -0.77), (x_tab_L + 0.05, -0.44)], 15.0, 28.0)

    x_tab_R = x_in_R + tab_clear
    tab_R = (box_bounds(x_tab_R, EXT_X1, 2.6, 11.6, tab_z_bot, SPLIT_Z + 0.4) & outer_clip)
    tab_R = tab_R - prism_xz_along_y([(x_tab_R - 0.1, tab_z_bot - 0.1), (x_tab_R + 0.35, tab_z_bot - 0.1), (x_tab_R - 0.1, tab_z_bot + 0.35)], 2.0, 12.2)
    tab_R = tab_R - prism_xz_along_y([(x_tab_R - 0.05, -1.73), (x_in_R + 0.38, -1.40), (x_in_R + 0.38, -0.77), (x_tab_R - 0.05, -0.44)], 2.0, 12.2)

    y_tab_T = y_in_T + tab_clear
    tab_T = (box_bounds(22.4, 35.6, y_tab_T, EXT_Y1, tab_z_bot, SPLIT_Z + 0.4) & outer_clip)
    tab_T = tab_T - prism_yz_along_x([(y_tab_T - 0.1, tab_z_bot - 0.1), (y_tab_T + 0.35, tab_z_bot - 0.1), (y_tab_T - 0.1, tab_z_bot + 0.35)], 22.0, 36.0)
    tab_T = tab_T - prism_yz_along_x([(y_tab_T - 0.05, -1.73), (y_in_T + 0.38, -1.40), (y_in_T + 0.38, -0.77), (y_tab_T - 0.05, -0.44)], 22.0, 36.0)

    y_tab_B = y_in_B - tab_clear
    tab_B = (box_bounds(52.6, 65.8, EXT_Y0, y_tab_B, tab_z_bot, SPLIT_Z + 0.4) & outer_clip)
    tab_B = tab_B - prism_yz_along_x([(y_tab_B + 0.1, tab_z_bot - 0.1), (y_tab_B - 0.35, tab_z_bot - 0.1), (y_tab_B + 0.1, tab_z_bot + 0.35)], 52.2, 66.2)
    tab_B = tab_B - prism_yz_along_x([(y_tab_B + 0.05, -1.73), (y_in_B - 0.38, -1.40), (y_in_B - 0.38, -0.77), (y_tab_B + 0.05, -0.44)], 52.2, 66.2)

    return as_solid(front_bezel + tab_L + tab_R + tab_T + tab_B)


def build_board_ref() -> Solid:
    hole_centers = [(HOLE_X0, HOLE_Y0), (HOLE_X1, HOLE_Y0), (HOLE_X0, HOLE_Y1), (HOLE_X1, HOLE_Y1)]
    pcb = box_bounds(0.0, PCB_W, 0.0, PCB_H, -PCB_T, 0.0)
    for hx, hy in hole_centers:
        pcb = pcb - (Pos(hx, hy, -PCB_T / 2.0) * Cylinder(radius=HOLE_DIA / 2.0, height=PCB_T + 1.0))

    board_ref = (
        pcb
        + box_bounds(LCD_X0, LCD_X1 + 0.40, LCD_Y0, LCD_Y1, 0.0, LCD_T)
        + box_bounds(LDR_X0, LDR_X0 + LDR_W_EST, LDR_Y1 - LDR_H_EST, LDR_Y1, 0.0, 1.10)
        + box_bounds(LED_X0, LED_X0 + LED_SIZE, LED_Y0, LED_Y0 + LED_SIZE, 0.0, 1.60)
        + box_bounds(PCB_W - 7.0, PCB_W + 1.45, USBC_Y0, USBC_Y1, -PCB_T - USBC_H, -PCB_T)
        + box_bounds(PCB_W - 5.5, PCB_W, P1_Y0, P1_Y1, -PCB_T - BACK_MAX_H, -PCB_T)
        + box_bounds(BAT_X0, BAT_X1, PCB_H - JST2_DEPTH_Y, PCB_H, -PCB_T - BACK_MAX_H, -PCB_T)
        + box_bounds(SW1_X0, SW1_X1, PCB_H - 3.2, PCB_H + SW1_PROTRUDE, -PCB_T - 2.5, -PCB_T)
        + box_bounds(SPK_X0, SPK_X1, PCB_H - JST2_DEPTH_Y, PCB_H, -PCB_T - BACK_MAX_H, -PCB_T)
        + box_bounds(RST_X0, RST_X0 + BTN_W, BTN_Y0, BTN_Y1, -PCB_T - BTN_BACK_H, -PCB_T)
        + box_bounds(BOOT_X0, BOOT_X0 + BTN_W, BTN_Y0, BTN_Y1, -PCB_T - BTN_BACK_H, -PCB_T)
        + box_bounds(CN1_X0, CN1_X1, 0.0, 5.5, -PCB_T - BACK_MAX_H, -PCB_T)
        + box_bounds(P3_X0, P3_X1, 0.0, 5.5, -PCB_T - BACK_MAX_H, -PCB_T)
        + box_bounds(SD_X0, SD_X1, 0.0, 14.5, -PCB_T - SD_H, -PCB_T)
        + box_bounds(35.8, 47.25, -0.8, 11.0, -PCB_T - 1.6, -PCB_T - 0.6)
        + box_bounds(6.3, 24.5, 13.5, 31.5, -PCB_T - 3.1, -PCB_T)
    )
    return as_solid(board_ref)


def build_stylus_ref() -> Solid:
    """Reference Ø3.93 x 76.0mm stylus seated in the two top clips (tip on left, shaft centered)."""
    cx = PCB_W / 2.0  # 36.975 mm -> spans [-1.025, +74.975] inside [-3.20, +77.15] case width!
    r = STYLUS_DIA / 2.0
    tip_len = 6.50
    body_len = STYLUS_LEN - tip_len  # 69.50 mm: spans [5.475, 74.975]
    body = Pos(cx + tip_len / 2.0, CLIP_YC, CLIP_ZC) * Rot(0, 90, 0) * Cylinder(
        radius=r, height=body_len
    )
    tip = Pos(cx - STYLUS_LEN / 2.0 + tip_len / 2.0, CLIP_YC, CLIP_ZC) * Rot(0, -90, 0) * Cone(
        bottom_radius=r, top_radius=0.65, height=tip_len
    )
    return as_solid(body + tip)


# ==============================================================================
# 4. Generate & Verify Both Variants: cad/flat/ and cad/with_stylus/
# ==============================================================================
base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

back_flat_s = build_base_back_shell()
front_bezel_s = build_front_bezel()
board_ref_s = build_board_ref()

# Build with_stylus back shell by unioning the 2 support-free top C-clips onto back_flat_s
back_stylus = back_flat_s
for cx0, cx1 in CLIP_SPANS_X:
    back_stylus = back_stylus + build_stylus_clip(cx0, cx1)
back_stylus_s = as_solid(back_stylus)
stylus_ref_s = build_stylus_ref()

import trimesh


def export_variant(
    subdir: str,
    back_s: Solid,
    front_s: Solid,
    board_s: Solid,
    extra_refs: list[tuple[str, Solid, tuple[float, float, float]]] | None = None,
) -> Compound:
    vdir = os.path.join(base_dir, subdir)
    os.makedirs(vdir, exist_ok=True)

    back_c = Solid(back_s.wrapped)
    back_c.label = "back_shell"
    back_c.color = Color(0.45, 0.55, 0.68)

    front_c = Solid(front_s.wrapped)
    front_c.label = "front_bezel"
    front_c.color = Color(0.78, 0.83, 0.88)

    board_c = Solid(board_s.wrapped)
    board_c.label = "cyd24_board_ref"
    board_c.color = Color(0.95, 0.76, 0.18)

    assy_children = [back_c, front_c, board_c]
    if extra_refs:
        for lbl, rs, col in extra_refs:
            rc = Solid(rs.wrapped)
            rc.label = lbl
            rc.color = Color(*col)
            assy_children.append(rc)

    # Pairwise OpenCASCADE B-Rep interference check across ALL solids
    for i in range(len(assy_children)):
        for j in range(i + 1, len(assy_children)):
            inter = assy_children[i] & assy_children[j]
            vol = 0.0 if inter is None else (
                sum(x.volume for x in inter.solids()) if len(inter.solids()) > 0 else 0.0
            )
            assert vol < 1e-5, (
                f"[{subdir}] Interference between {assy_children[i].label} "
                f"and {assy_children[j].label}: {vol:.5f} mm^3"
            )

    back_print = Pos(0, 0, -BACK_EXT_Z) * back_c
    front_print = Pos(0, PCB_H, FRONT_FACE_Z) * Rot(180, 0, 0) * front_c
    back_y_max = back_print.bounding_box().max.Y
    front_y_min = front_print.bounding_box().min.Y
    plate_shift_y = (back_y_max - front_y_min) + 10.0
    plate_print = Compound(children=[back_print, Pos(0, plate_shift_y, 0) * front_print])

    assy = Compound(children=assy_children)

    export_stl(back_print, os.path.join(vdir, "cyd24_back_shell.stl"))
    export_stl(front_print, os.path.join(vdir, "cyd24_front_bezel.stl"))
    export_stl(plate_print, os.path.join(vdir, "cyd24_print_plate.stl"))
    export_step(Compound(children=[back_c, front_c]), os.path.join(vdir, "cyd24_case_only.step"))
    export_step(assy, os.path.join(vdir, "cyd24_assembly.step"))

    for stl_name in ("cyd24_back_shell.stl", "cyd24_front_bezel.stl"):
        m = trimesh.load(os.path.join(vdir, stl_name), force="mesh")
        assert m.is_watertight and m.is_volume, f"[{subdir}] {stl_name} is not watertight!"
        print(
            f"[OK] {subdir}/{stl_name}: watertight=True, "
            f"volume={m.volume:.1f} mm^3, triangles={len(m.faces)}"
        )
    print(f"[OK] {subdir}: {len(assy_children)}-body interference audit = 0.000 mm^3!")
    return assy


assy_flat = export_variant("flat", back_flat_s, front_bezel_s, board_ref_s)
assy_stylus = export_variant(
    "with_stylus",
    back_stylus_s,
    front_bezel_s,
    board_ref_s,
    extra_refs=[("stylus_ref", stylus_ref_s, (0.18, 0.72, 0.55))],
)

# Expose `part` for ocp_viewer / GemCAD default preview (shows the stylus-holder assembly)
part = assy_stylus
