import math
from build123d import *

# ==========================================
# 1. 実測パラメータ (単位: mm)
# 座標系: 液晶正面を見て 左下=(0, 0), 基板裏面 Z=0
# ==========================================
PCB_W = 73.95
PCB_H = 43.05
PCB_T = 1.20

# 四隅ネジ穴 (内側間距離 + 穴径 から中心ピッチ算出)
HOLE_D = 3.20
HOLE_PITCH_X = (65.25 + 65.50) / 2 + HOLE_D  # 68.575
HOLE_PITCH_Y = 33.55 + HOLE_D                # 36.750

# 液晶外枠・表示窓
LCD_W = 60.40
LCD_H = 42.46
LCD_T = 3.62
LCD_LEFT = 8.00
LCD_TOP = 0.20

WIN_MARGIN_TOP = 2.58
WIN_MARGIN_BOT = 2.66
WIN_MARGIN_LEFT = 2.34
WIN_MARGIN_RIGHT = 6.67

# センサー・LED (表面)
R21_LEFT, R21_TOP = 1.49, 6.53
LED1_LEFT, LED1_BOT = 1.05, 6.31

# 裏面最大部品高さ (SWT両端コネクタ)
BACK_COMP_H = 4.81

# スタイラス実寸
STYLUS_D = 3.93
STYLUS_LEN = 76.0

# ==========================================
# 2. ケース・スタンド・スナップ設計パラメータ
# ==========================================
TOL = 0.35              # 基板周囲のクリアランス (片側)
WALL = 2.60             # 外壁厚 (スナップ強度確保のため2.6mm)
FRONT_BEZEL_T = 1.80    # 前面ベゼル厚
BACK_FLOOR_T = 2.00     # 背面壁厚
CORNER_R = 3.00

LCD_Z_CLEAR = 0.20      # 液晶表面とベゼル裏の隙間
BACK_Z_CLEAR = 0.80     # 裏面最高部品と底板の隙間

# 卓上スタンド設定
TILT_DEG = 65.0         # 画面の角度 (水平からの仰角: 60〜65°が見やすい)
STAND_LIFT = 3.00       # ケース下後角から机までの持ち上げ量
STAND_BACK_FWD = -34.0  # 後ろ足の張り出し (負が大きいほど後ろに倒れにくい)
STAND_TOP_Y = 32.0      # スタンド接合上端 (RST/BOOT=40.38mm を避ける)

# スタイラス収納設定
STYLUS_CLEAR = 0.55     # 3Dプリント横穴クリアランス (きつければ +0.1〜0.2)
STYLUS_HOLE_DEPTH = 64.0 # 穴深さ (76 - 64 = 12mm 露出)

# スナップフィット設定 (硬すぎたら HOOK_DEPTH を 0.40 に調整)
TAB_T = 1.15            # 爪の板厚
TAB_L = 4.60            # 爪の長さ
HOOK_DEPTH = 0.50       # 引っかかり突起の出っ張り
SNAP_CLEAR = 0.15       # 爪と受け溝の隙間

# 位置決めピン & 押さえボス (ネジなし固定)
PIN_D = 2.75            # 基板穴 3.2mm に対する位置決めピン径
PIN_H = 1.10            # 基板厚 1.2mm より僅かに低く
BOSS_OD = 4.00          # センサー/LED との干渉を避けた細め径

# ------------------------------------------
# 算出値
# ------------------------------------------
INNER_W = PCB_W + TOL * 2
INNER_H = PCB_H + TOL * 2
OUTER_W = INNER_W + WALL * 2
OUTER_H = INNER_H + WALL * 2

X_MIN = -(TOL + WALL)
X_MAX = PCB_W + TOL + WALL
Y_MIN = -(TOL + WALL)
Y_MAX = PCB_H + TOL + WALL

Z_PCB_TOP = PCB_T
Z_FRONT_INNER = Z_PCB_TOP + LCD_T + LCD_Z_CLEAR   # 5.02
Z_FRONT_TOP = Z_FRONT_INNER + FRONT_BEZEL_T       # 6.82
Z_BACK_INNER = -(BACK_COMP_H + BACK_Z_CLEAR)      # -5.61
Z_BACK_BOT = Z_BACK_INNER - BACK_FLOOR_T          # -7.61

hx_off = (PCB_W - HOLE_PITCH_X) / 2
hy_off = (PCB_H - HOLE_PITCH_Y) / 2
HOLE_PTS = [
    (hx_off, hy_off),
    (PCB_W - hx_off, hy_off),
    (hx_off, PCB_H - hy_off),
    (PCB_W - hx_off, PCB_H - hy_off),
]

# 机座標 <-> 基板(Y, Z) 変換ヘルパー
THETA = math.radians(TILT_DEG)
SIN_T, COS_T = math.sin(THETA), math.cos(THETA)

def yz_to_desk(y: float, z: float) -> tuple[float, float]:
    """基板(Y, Z) -> 机座標(fwd:前が正, up:上が正)"""
    return (-y * COS_T + z * SIN_T, y * SIN_T + z * COS_T)

def desk_to_yz(fwd: float, up: float) -> tuple[float, float]:
    """机座標(fwd, up) -> 基板(Y, Z)"""
    return (-fwd * COS_T + up * SIN_T, fwd * SIN_T + up * COS_T)

# ==========================================
# 3. 側面ポート開口定義 (正面基準)
# ==========================================
CUTOUTS = []

def add_side_cutout(edge: str, pos_center: float, width: float, z_min: float, z_max: float, margin: float = 0.6):
    w = width + margin * 2
    h = (z_max - z_min) + margin
    cz = (z_max + z_min) / 2
    depth = WALL + TOL + 4.0
    if edge == "right":
        CUTOUTS.append((PCB_W + WALL / 2, pos_center, cz, depth, w, h))
    elif edge == "top":
        CUTOUTS.append((pos_center, PCB_H + WALL / 2, cz, w, depth, h))
    elif edge == "bottom":
        CUTOUTS.append((pos_center, -WALL / 2, cz, w, depth, h))

# 右辺: USB-C (上端から19.48mmが金具上フチ, 幅約9mm -> プラグ余裕込みで11.6mm)
usbc_cy = PCB_H - (19.48 + 4.5)
add_side_cutout("right", usbc_cy, width=10.4, z_min=-4.8, z_max=1.2, margin=0.6)

# 右辺: USB-C上 4pin コネクタ (USB-Cの上4.17mmに幅7.05mm)
c4_right_cy = PCB_H - (19.48 - 4.17 - 7.05 / 2)
add_side_cutout("right", c4_right_cy, width=7.05, z_min=-4.8, z_max=0.2, margin=0.6)

# 上辺: 電源スイッチ SW1/SWT (右端から17.34mm, 押す部4.92mm, 基板から+0.4mm突出対応)
sw1_cx = PCB_W - 17.34 - 4.92 / 2
add_side_cutout("top", sw1_cx, width=5.6, z_min=-4.6, z_max=2.0, margin=0.7)

# 上辺: 2pin コネクタ × 2 (右端から8.67mm, 25.54mm / 幅4.38mm)
add_side_cutout("top", PCB_W - 8.67 - 4.38 / 2, width=4.38, z_min=-5.0, z_max=0.2, margin=0.6)
add_side_cutout("top", PCB_W - 25.54 - 4.38 / 2, width=4.38, z_min=-5.0, z_max=0.2, margin=0.6)

# 下辺: microSD スロット (右端から28mm, 幅14.79mm)
sd_cx = PCB_W - 28.0 - 14.79 / 2
add_side_cutout("bottom", sd_cx, width=15.6, z_min=-4.4, z_max=0.4, margin=0.7)

# 下辺: 4pin コネクタ × 2 (左端7.25mm 幅7.04mm / 左端19.23mm 幅7.07mm)
add_side_cutout("bottom", 7.25 + 7.04 / 2, width=7.04, z_min=-4.8, z_max=0.2, margin=0.6)
add_side_cutout("bottom", 19.23 + 7.07 / 2, width=7.07, z_min=-4.8, z_max=0.2, margin=0.6)

# ==========================================
# 4. スナップフィット配置 (全ポート非干渉の4か所)
# (辺, 中心座標, タブ幅)
# ==========================================
SNAP_SPECS = [
    ("left",   21.50, 12.0),  # 左辺中央 (ポートなし)
    ("right",   8.75,  5.5),  # 右辺下部 (右下ボスとUSB-Cの間)
    ("top",    24.00, 14.0),  # 上辺左寄り (左2pinより左)
    ("bottom", 58.00, 10.0),  # 下辺右寄り (microSDより右)
]

def snap_plane(edge: str, center: float) -> Plane:
    """
    ローカル座標:
      X = 内壁(基板クリアランス面)から外側方向が正
      Y = 基板の +Z 方向 (フロント側が正、バック側が負)
      Z = 辺に沿った方向 (押し出し方向)
    """
    if edge == "left":
        return Plane(origin=(-TOL, center, 0), x_dir=(-1, 0, 0), z_dir=(0, 1, 0))
    elif edge == "right":
        return Plane(origin=(PCB_W + TOL, center, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    elif edge == "top":
        return Plane(origin=(center, PCB_H + TOL, 0), x_dir=(0, 1, 0), z_dir=(-1, 0, 0))
    elif edge == "bottom":
        return Plane(origin=(center, -TOL, 0), x_dir=(0, -1, 0), z_dir=(1, 0, 0))
    raise ValueError(edge)

# ==========================================
# 5. フロントケース (Z = 0 ～ Z_FRONT_TOP)
# ==========================================
with BuildPart() as front_case:
    # 外殻ブロック
    with BuildSketch(Plane.XY):
        with Locations((PCB_W / 2, PCB_H / 2)):
            RectangleRounded(OUTER_W, OUTER_H, CORNER_R)
    extrude(amount=Z_FRONT_TOP)

    # 内側ポケット (基板＋液晶収容)
    with BuildSketch(Plane.XY):
        with Locations((PCB_W / 2, PCB_H / 2)):
            RectangleRounded(INNER_W, INNER_H, max(1.0, CORNER_R - WALL))
    extrude(amount=Z_FRONT_INNER, mode=Mode.SUBTRACT)

    # 四隅の基板押さえボス (ネジなし挟み込み用)
    boss_h = Z_FRONT_INNER - Z_PCB_TOP
    with Locations([(x, y, Z_PCB_TOP) for x, y in HOLE_PTS]):
        Cylinder(BOSS_OD / 2, boss_h, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 液晶表示窓 (タッチしやすい斜めベゼル: ロフト抜き)
    win_x0 = LCD_LEFT + WIN_MARGIN_LEFT
    win_w = LCD_W - WIN_MARGIN_LEFT - WIN_MARGIN_RIGHT
    win_y1 = PCB_H - (LCD_TOP + WIN_MARGIN_TOP)
    win_h = LCD_H - WIN_MARGIN_TOP - WIN_MARGIN_BOT
    win_cx = win_x0 + win_w / 2
    win_cy = win_y1 - win_h / 2

    with BuildSketch(Plane.XY.offset(Z_FRONT_INNER - 0.1)):
        with Locations((win_cx, win_cy)):
            RectangleRounded(win_w, win_h, 0.8)
    with BuildSketch(Plane.XY.offset(Z_FRONT_TOP + 0.1)):
        with Locations((win_cx, win_cy)):
            RectangleRounded(win_w + 2.4, win_h + 2.4, 1.4)
    loft(mode=Mode.SUBTRACT)

    # 照度センサー (R21) & RGB LED (LED1) 光路窓 (内壁を傷めないよう僅かに内側寄せ)
    r21_pt = (R21_LEFT + 0.3, PCB_H - R21_TOP)
    led1_pt = (LED1_LEFT + 0.35, LED1_BOT)
    with Locations([(r21_pt[0], r21_pt[1], Z_PCB_TOP), (led1_pt[0], led1_pt[1], Z_PCB_TOP)]):
        Cylinder(1.5, Z_FRONT_TOP, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # スナップフィットの爪 (フロント側から -Z へ伸びる弾性タブ)
    # 断面: X=内壁からの距離, Y=Z高さ (上側45°キャッチで印刷時サポート不要)
    tab_pts = [
        (0.0, 0.8),
        (TAB_T, 0.8),
        (TAB_T, -2.4),
        (TAB_T + HOOK_DEPTH, -2.4 - HOOK_DEPTH),        # 45° 引っかかり面
        (TAB_T + HOOK_DEPTH, -3.5),
        (TAB_T, -TAB_L),                                # 差し込みリードイン
        (0.0, -TAB_L),
    ]
    for edge, center, width in SNAP_SPECS:
        with BuildSketch(snap_plane(edge, center)):
            Polygon(*tab_pts)
        extrude(amount=width / 2, both=True)

    # 側面ポート開口
    for cx, cy, cz, sx, sy, sz in CUTOUTS:
        with Locations((cx, cy, cz)):
            Box(sx, sy, sz, mode=Mode.SUBTRACT)

# ==========================================
# 6. バックケース + 卓上スタンド一体型 + スタイラス収納
# ==========================================
with BuildPart() as back_case:
    # ケース本体外殻
    with BuildSketch(Plane.XY.offset(Z_BACK_BOT)):
        with Locations((PCB_W / 2, PCB_H / 2)):
            RectangleRounded(OUTER_W, OUTER_H, CORNER_R)
    extrude(amount=-Z_BACK_BOT)

    # --- 卓上スタンド (ウェッジ土台) を背面に一体化 ---
    # 角丸終点 (Y_MIN + CORNER_R) から STAND_TOP_Y までを接続
    u_low = Y_MIN + CORNER_R
    fwd_low, up_low = yz_to_desk(u_low, Z_BACK_BOT)
    _, up_bot_corner = yz_to_desk(Y_MIN, Z_BACK_BOT)
    up_desk = up_bot_corner - STAND_LIFT

    pt_A = (STAND_TOP_Y, Z_BACK_BOT + 0.8)              # 背面との上接合点 (重なり0.8mm)
    pt_B = (u_low, Z_BACK_BOT + 0.8)                    # 背面との下接合点
    pt_C = desk_to_yz(fwd_low, up_desk)                 # 底面前端
    pt_D = desk_to_yz(STAND_BACK_FWD, up_desk)          # 底面後端
    pt_E = desk_to_yz(STAND_BACK_FWD, up_desk + 6.5)    # 後端の立ち上がり

    # YZ 断面を左端 X_MIN から右端 X_MAX まで押し出し
    yz_plane = Plane(origin=(X_MIN, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    with BuildSketch(yz_plane):
        Polygon(pt_A, pt_B, pt_C, pt_D, pt_E)
    extrude(amount=OUTER_W)

    # --- スタイラス収納トンネル (左側面から差し込み・サポートレス涙型断面) ---
    sty_r = (STYLUS_D + STYLUS_CLEAR) / 2
    sty_fwd = (fwd_low + STAND_BACK_FWD) / 2 - 1.5
    sty_up = up_desk + sty_r + 3.8
    sty_y, sty_z = desk_to_yz(sty_fwd, sty_up)

    # 机の上方向(+up)に 45° の屋根を付けたティアドロップ穴
    sty_plane = Plane(origin=(X_MIN - 0.5, sty_y, sty_z),
                      x_dir=(0, -COS_T, SIN_T),   # 机の前方向
                      z_dir=(1, 0, 0))            # +X (左側面から右方向へ掘る)
    with BuildSketch(sty_plane):
        Circle(sty_r)
        # 天井オーバーハング対策の45°三角屋根
        r45 = sty_r * math.sqrt(2)
        Polygon((0, r45), (-sty_r / math.sqrt(2), sty_r / math.sqrt(2)), (sty_r / math.sqrt(2), sty_r / math.sqrt(2)))
    extrude(amount=STYLUS_HOLE_DEPTH + 0.5, mode=Mode.SUBTRACT)

    # 差し込み口を広げた導入面取り (左側面)
    with BuildSketch(sty_plane):
        Circle(sty_r + 1.0)
    with BuildSketch(sty_plane.offset(1.6)):
        Circle(sty_r)
    loft(mode=Mode.SUBTRACT)

    # --- 内側ポケット (基板裏面部品の収容) ---
    with BuildSketch(Plane.XY.offset(Z_BACK_INNER)):
        with Locations((PCB_W / 2, PCB_H / 2)):
            RectangleRounded(INNER_W, INNER_H, max(1.0, CORNER_R - WALL))
    extrude(amount=-Z_BACK_INNER + 0.5, mode=Mode.SUBTRACT)

    # 四隅のスタンドオフ柱 + 基板位置決めピン (ネジ不要)
    pillar_h = -Z_BACK_INNER
    with Locations([(x, y, Z_BACK_INNER) for x, y in HOLE_PTS]):
        Cylinder(BOSS_OD / 2 + 0.3, pillar_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations([(x, y, 0.0) for x, y in HOLE_PTS]):
        # 先端をわずかに細くして基板を入れやすくする
        Cone(PIN_D / 2, PIN_D / 2 - 0.25, PIN_H, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 裏面 RST / BOOT ボタンアクセス穴 (左端12.33 / 15.92, 幅3.34, 上端2.67)
    rst_cx = 12.33 + 3.34 / 2
    boot_cx = 15.92 + 3.34 / 2
    btn_cy = PCB_H - 2.67
    with Locations([(rst_cx, btn_cy, Z_BACK_BOT - 0.5), (boot_cx, btn_cy, Z_BACK_BOT - 0.5)]):
        Cylinder(1.3, BACK_FLOOR_T + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # スナップフィットの受け溝 + 分解用リリース小窓
    for edge, center, width in SNAP_SPECS:
        w_slot = width + 0.6
        # タブ収容用の内側逃がし段差
        with BuildSketch(snap_plane(edge, center)):
            Polygon(
                (-0.2, 0.5),
                (TAB_T + SNAP_CLEAR, 0.5),
                (TAB_T + SNAP_CLEAR, -(TAB_L + 0.4)),
                (-0.2, -(TAB_L + 0.4)),
            )
        extrude(amount=w_slot / 2, both=True, mode=Mode.SUBTRACT)

        # フックが掛かる貫通ロック窓 (ここから押せば外せる)
        with BuildSketch(snap_plane(edge, center)):
            Polygon(
                (TAB_T, -2.35),
                (WALL + 0.5, -2.35),
                (WALL + 0.5, -4.15),
                (TAB_T, -4.15),
            )
        extrude(amount=w_slot / 2, both=True, mode=Mode.SUBTRACT)

    # 側面ポート開口
    for cx, cy, cz, sx, sy, sz in CUTOUTS:
        with Locations((cx, cy, cz)):
            Box(sx, sy, sz, mode=Mode.SUBTRACT)

# ==========================================
# 7. 印刷姿勢へ自動変換して STL / STEP 書き出し
# ==========================================
# フロント: 前面ベゼルを下 (Z=0) にして印刷
front_print = front_case.part.rotate(Axis.X, 180)
front_print = front_print.move(Location((0, 0, -front_print.bounding_box().min.Z)))

# バック＋スタンド: スタンド底面を Z=0 に接地して印刷
back_print = back_case.part.rotate(Axis.X, TILT_DEG)
back_print = back_print.move(Location((0, 0, -back_print.bounding_box().min.Z)))

# 組立て確認用 (卓上に置いた状態)
front_desk = front_case.part.rotate(Axis.X, TILT_DEG)
dz_desk = -back_case.part.rotate(Axis.X, TILT_DEG).bounding_box().min.Z
front_desk = front_desk.move(Location((0, 0, dz_desk)))
assembly = Compound(children=[front_desk, back_print])

export_stl(front_print, "cyd_front.stl")
export_stl(back_print, "cyd_back_stand.stl")
export_step(assembly, "cyd_assembly.step")
print("書き出し完了: cyd_front.stl / cyd_back_stand.stl / cyd_assembly.step")

# ==========================================
# 8. OCP CAD Viewer プレビュー (仮想PCB & スタイラス付き)
# ==========================================
# try:
#     from ocp_vscode import show, set_port, Camera
#     set_port(3939)

#     # 干渉目視チェック用の仮基板 & 仮スタイラス
#     pcb_dummy = Box(PCB_W, PCB_H, PCB_T, align=(Align.MIN, Align.MIN, Align.MIN))
#     pcb_dummy = pcb_dummy.rotate(Axis.X, TILT_DEG).move(Location((0, 0, dz_desk)))

#     sty_dummy = Cylinder(STYLUS_D / 2, STYLUS_LEN)
#     sty_dummy = sty_dummy.rotate(Axis.Y, 90).move(
#         Location((X_MIN + STYLUS_HOLE_DEPTH - STYLUS_LEN / 2, sty_y, sty_z))
#     )
#     sty_dummy = sty_dummy.rotate(Axis.X, TILT_DEG).move(Location((0, 0, dz_desk)))

#     show(
#         front_desk, back_print, pcb_dummy, sty_dummy,
#         names=["Front_Bezel", "Back_Stand", "PCB_Ref", "Stylus_Ref"],
#         colors=["#f08c2e", "#3b6e8c", "#d4b82c", "#222222"],
#         alphas=[0.9, 1.0, 0.5, 0.8],
#     )
# except Exception:
#     pass
