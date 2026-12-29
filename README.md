# CYD 2.4 (`HW-950` / `ESP32-024`) 仕様・開発

2.4インチ液晶一体型 ESP32 開発ボード / CYD 2.4 の開発メモ

## 購入情報

- **購入先**: Amazon Haul（60% OFF セールにて）
- **リンク**: https://link.amazon/B0fT4cu2j (PR)
---

## 1. スペック

| 項目 | 実機仕様 | 確認根拠 |
| :--- | :--- | :--- |
| **基板シルク型番** | **`HW-950`** / **`ESP32-024`** | 基板表裏シルク（`ESP32-2432S024R` 相当） |
| **SoC / リビジョン** | **`ESP32-D0WDQ5` (Rev 3)** / Dual-Core 240MHz | `ESP.getChipModel()` 実機出力 |
| **モジュール刻印** | `ESP-32 WiFi+BT N4XX` | **Flash 4MB (`N4`) / PSRAM 非搭載 (`XX`)** |
| **USB-シリアル変換** | **`CH340C`**（クロック内蔵16ピンSOIC） | 裏面実装確認・Linuxでは `/dev/ttyUSB0` |
| **無線機能** | Wi-Fi 2.4GHz / Bluetooth v4.2 & BLE | 実機Wi-Fiスキャン確認済み（10 AP検出・最大 `-22 dBm` と感度良好） |
| **ディスプレイ** | 2.4インチ TFT カラー液晶 / 解像度 **240×320** | 横向き `setRotation(1)` (320×240) で四隅・色順・PWM調光確認済み |
| **LCDドライバ** | **ILI9341**（`TFT_eSPI` の **`ILI9341_2_DRIVER`**） | 実機表示確認済み |
| **タッチパネル** | **感圧式（`XPT2046` / HSPI共有 `CS=33`）** | 実機キャリブレーション済み：`{ 364, 3512, 279, 3547, 3 }` |
| **電源 / バッテリー** | USB Type-C 5V / **LiPo充放電回路 ＋ 電源スイッチ (`SW1`)** | 裏面 `2R2` インダクタ・電源IC・2ピンJST・`SW1` 実装確認済み |

### 基板上の実装パーツ・空きランド確認メモ

この手の中華基板で省略されがちな周辺部品も実装済み

* **表面（液晶左ベゼル）**
  * **左上 (`R21`)**: **照度センサー（SMD型 CdS / LDR）実装済み**。表面に配置されているため液晶バックライト漏れの影響を受けにくい構造です。
  * **左下 (`LED1`)**: **5050 フルカラー RGB LED 実装済み**。※ピン未初期化時は赤色（`GPIO 4`）がうっすら点灯します（正常挙動）。
* **裏面**
  * **実装済み**: microSDスロット (`TF1`)、感圧タッチIC（`BOOT` ボタン上の16ピンTSSOP）、オーディオアンプIC（8ピンSOIC）＋スピーカー2ピン端子、バッテリー管理IC＋バッテリー2ピン端子＋電源スライドスイッチ (`SW1`)、`BOOT` / `RST` ボタン、4ピン拡張コネクタ3種 (`P1`, `P3`, `CN1`)。
  * **未実装（空きランド・仕様）**:
    * `FPC1`（`CH340C` 左下の6ピンFPC枠）: 静電容量タッチ版（`2432S024C`）専用パターンのため未実装。
    * `U4`（ESP32モジュール直上の8ピンSOP枠）: 外付けSPI Flash / PSRAM用の予備パターンのため未実装。

---

## 2. GPIO ピン配置一覧

### 2.1 ディスプレイ（HSPI）— **動作確認済み**

| 機能 | GPIO | 設定マクロ (`TFT_eSPI`) | 備考 |
| :--- | :---: | :--- | :--- |
| **MISO** | `GPIO 12` | `TFT_MISO=12` | HSPI MISO |
| **MOSI** | `GPIO 13` | `TFT_MOSI=13` | HSPI MOSI |
| **SCLK** | `GPIO 14` | `TFT_SCLK=14` | HSPI SCK（40MHz動作確認済み） |
| **CS** | `GPIO 15` | `TFT_CS=15` | チップセレクト |
| **DC (RS)** | `GPIO 2` | `TFT_DC=2` | データ / コマンド切替 |
| **RST** | `EN` 共有 | `TFT_RST=-1` | ESP32本体のリセットと共有 |
| **BL (バックライト)** | **`GPIO 27`** | `TFT_BL=27` | **`HIGH` で点灯**（PWMで輝度調整可能） |

> **2.8インチ版との違い**: 2.8インチ版 CYD（`ESP32-2432S028R`）はバックライトが `GPIO 21` ですが、**本機（2.4インチ版）は `GPIO 27`** です。

### 2.2 タッチパネル（感圧式 / XPT2046 系）

2.8インチ版と異なり、**LCDと同じ HSPI バス（`12` / `13` / `14`）を共有**する設計です。`TFT_eSPI` 標準の `tft.getTouch()` が利用できます。

| 機能 | GPIO | 設定マクロ / 備考 |
| :--- | :---: | :--- |
| **T_CLK / T_DIN / T_DO** | `14` / `13` / `12` | LCD の HSPI と共有 |
| **T_CS** | `GPIO 33` | `TOUCH_CS=33`（`SPI_TOUCH_FREQUENCY=2500000`） |
| **T_IRQ** | `GPIO 36` | タッチ割り込み（入力専用ピン） |

### 2.3 microSD カードスロット（`TF1` / VSPI）

LCD・タッチ（HSPI）とは別系統の **VSPI** に配線されているため、バス競合なしで併用できます。

| 機能 | GPIO | 備考 |
| :--- | :---: | :--- |
| **SD_CS** | `GPIO 5` | チップセレクト |
| **SD_SCLK** | `GPIO 18` | VSPI SCK |
| **SD_MISO** | `GPIO 19` | VSPI MISO |
| **SD_MOSI** | `GPIO 23` | VSPI MOSI |

### 2.4 オンボード周辺機器・ボタン

| 部品 | 基板表記 | GPIO | 極性・仕様 |
| :--- | :---: | :---: | :--- |
| **RGB LED (赤)** | `LED1` (表左下) | `GPIO 4` | **Active-Low**（`LOW` で点灯、`HIGH` で消灯） |
| **RGB LED (緑)** | `LED1` (表左下) | `GPIO 16` | **Active-Low**（`LOW` で点灯、`HIGH` で消灯） |
| **RGB LED (青)** | `LED1` (表左下) | `GPIO 17` | **Active-Low**（`LOW` で点灯、`HIGH` で消灯） |
| **照度センサー (CdS)** | `R21` (表左上) | `GPIO 34` | `ADC1_CH6` / **明るい室内では `0`・真っ暗にすると数値上昇**（`1MΩ` 分圧のため） |
| **スピーカー出力** | 裏面右中 2ピン | `GPIO 26` | DAC2 → 裏面8ピンアンプIC → 2ピンJST端子 |
| **BOOT ボタン** | `BOOT` (裏右下) | `GPIO 0` | 押下時 `LOW`（起動時ブートストラップピン） |
| **RESET ボタン** | `RST` (裏右下) | `EN` | ハードウェアリセット |
| **USB シリアル** | USB-C / `CH340C` | `GPIO 1` (TX) / `GPIO 3` (RX) | `Serial` (UART0) |

### 2.5 裏面拡張コネクタ

すべて **1.25mm ピッチ（Molex PicoBlade 互換 / 通販通称 `MX1.25` または `JST 1.25mm`）** です。
※ロック爪付きの `JST GH (1.25mm)` や、Qwiic等の `JST SH (1.0mm)`、Grove/電池用の `JST PH (2.0mm)` とは形状・ピッチが異なるため購入時は注意してください。

本機は感圧式タッチモデルのため、静電容量タッチ版で起きる `IO21` の割り込み競合はなく、**I2C（`IO21` / `IO22`）を外部センサー用にそのまま自由に使えます**。

| コネクタ | 位置・挿し向き | シルク表記（ピン順） | 用途 |
| :--- | :--- | :--- | :--- |
| **`CN1`** | 裏面左下・**下側面向き** | **`3V3` / `IO21` / `IO22` / `GND`** | **外部 I2C センサー接続に最適**（3.3V電源付き、`Wire.begin(21, 22)`） |
| **`P3`** | 裏面左下・**下側面向き** | **`IO21` / `IO22` / `IO35` / `GND`** | 拡張GPIO / アナログ入力（`IO35` は入力専用・電源ピンなし） |
| **`P1`** | 裏面右・**右側面向き**（USB-C上） | **`G` / `RX` / `TX` / `+5V`** | 外部 5V 給電 / UART0 シリアル直結（`CH340C` と共有） |
| **バッテリー** | 裏面上部右（`SW1` 右）・**裏面垂直向き** | 2ピン JST | 3.7V LiPoバッテリー接続用（**※赤黒線の極性逆転に要注意**、`SW1` でON/OFF） |
| **スピーカー** | 裏面上部中（`SW1` 左）・**裏面垂直向き** | 2ピン JST | 8Ω 小型スピーカー接続用（付属の赤黒2ピンケーブルはこことバッテリーで同規格） |

---

## 3. 今後の開発でハマらないための注意点

1. **起動時に表面左下の赤LEDが光りっぱなしになる**
   * `GPIO 4`（赤LED・Active-Low）を初期化しないと薄く赤点灯します。LEDを使わないプロジェクトでも `setup()` の冒頭で `4, 16, 17` を `OUTPUT` + `HIGH` にしておくと完全に消灯できます。
2. **`TFT_eSPI` の設定は `platformio.ini` の `build_flags` で管理する**
   * `.pio/libdeps` 内の `User_Setup.h` を直接編集すると、ライブラリ更新時や別プロジェクト作成時に設定が消えます。現在の `platformio.ini` のように `-DUSER_SETUP_LOADED=1` を使う構成をそのまま流用してください。
3. **ドライバは `ILI9341_2_DRIVER` を維持する**
   * 実機で色順（RGBバー）および四隅の座標（320×240）が完全一致していることを確認済みです。無印の `ILI9341_DRIVER` に変える必要はありません。
4. **2.8インチ版 CYD (`ESP32-2432S028R`) の記事をそのままコピペしない**
   * バックライトピン（2.8インチ=`21` / **本機=`27`**）と、感圧タッチのSPIピン（2.8インチ=専用ピン `25,32,39` / **本機=HSPI共有 `14,13,12` + `CS=33`**）が異なります。
5. **PSRAM 非搭載（`N4XX`）のため全画面スプライトのメモリ消費に注意**
   * 実用空きヒープは約 200〜280KB です（Wi-Fi / BLE 使用時はさらに減少）。
   * `TFT_eSprite` で全画面（320×240, 16bit色）を確保すると連続 **153.6KB** を消費し、Wi-Fi併用時に確保失敗しやすいです。
   * **対策**: ① 書き換える領域だけの部分スプライトにする、② `sprite.setColorDepth(8)`（8bit色＝約76.8KB）を使う、③ LVGL を使う場合は描画バッファを `320 × 24` 行程度にする。
6. **Wi-Fi 使用中は `ADC2` ピンで `analogRead()` が使えない**
   * アナログ入力には必ず **`ADC1`（GPIO 32〜39）** を使ってください（内蔵CdSの `GPIO 34`、`P3` コネクタの `GPIO 35` はどちらも `ADC1` なので Wi-Fi と同時使用可能です）。
7. **入力専用ピン（`GPIO 34, 35, 36, 39`）には内部プルアップ抵抗がない**
   * `OUTPUT` 設定ができず、`INPUT_PULLUP` も効きません。`P3` の `IO35` にスイッチ等を繋ぐ場合は外付けプルアップ抵抗が必要です。
8. **アプリサイズが大きくなったらパーティションを変更する**
   * Wi-Fi + BLE + フォント等を入れると標準のアプリ領域（約1.3MB）を超えることがあります。OTA更新を使わない場合は `platformio.ini` に `board_build.partitions = huge_app.csv`（4MB Flashのうち約3MBをアプリに割当）を追記すると解決します。
9. **付属の赤黒2ピンケーブルとバッテリー極性に要注意（焼損防止）**
   * バッテリー端子とスピーカー端子は同じ 1.25mm 2ピン JST 規格ですが、市販のLiPoバッテリーや付属の赤黒ケーブルは**基板側と赤（＋）・黒（－）の向きが逆になっているケースが多発**しています。
   * スピーカーは逆でも鳴りますが、**バッテリー接続時は必ずテスターで基板ピンの `GND` 側を確認してから接続**してください（未接続のままケーブルだけ挿しっぱなしにするのも先端ショートの原因になるためNG）。
10. **Wi-Fi は 2.4GHz 帯のみ・microSD は FAT32 フォーマットを使う**
    * ESP32 の Wi-Fi は **2.4GHz 専用**です（5GHz の SSID には接続できません）。
    * microSD カードは Arduino 標準の `SD` ライブラリでは **FAT32（32GB以下推奨）** に対応しています（64GB以上の exFAT カードを使う場合は PC 側で FAT32 にフォーマットし直す必要があります）。
11. **照度センサー（`GPIO 34` / 表面左上の波型パターン素子 `R21`）は「明るいと `0`、暗いと数値が増える」特性**
    * 裏面の分圧プルアップ抵抗（`R15` / `R19` = `105` = **`1MΩ`**）が非常に大きいため、通常の明るい室内では **`analogRead(34)` は `0` を返すのが正常**です（故障ではありません）。
    * 横の液晶バックライトからの回り込み光や指を透ける光にも反応するため、広めに遮光するか部屋を暗くすると数値が上がります（実測目安：標準設定で室内明かり=`0`、手で広めに遮光=`20〜60` 前後。`analogSetPinAttenuation(34, ADC_0db)` を設定すると約3倍感度になります）。

---

## 4. ディレクトリ構成 ＆ マルチ実験 `platformio.ini`

1つのワークスペース内で `src/<実験フォルダ>/` を増やし、VS Code 下部ステータスバーの PlatformIO 環境選択（`env:xxx`）で書き込む実験を切り替える構成になっています。

```text
├── README.md                  # 基板仕様・開発リファレンス
├── case_size.md               # ケース採寸・クリアランス実績メモ
├── cad/                       # 3Dプリントケース (flat / with_stylus)
├── platformio.ini             # 共通設定([env]) ＋ 実験ターゲット([env:xxx])
├── include/
│   ├── cyd24_pins.h           # 共通ピン定義・実測タッチ補正値・初期化ヘルパー
│   ├── secrets.h.example      # Wi-Fi認証情報の雛形
│   └── secrets.h              # 実環境のSSID/パスワード (.gitignore 済み)
└── src/
    ├── 00_self_test/main.cpp  # ハードウェア診断・セルフテスト
    └── 01_.../main.cpp        # 新しい実験はフォルダを増やして追加
```

### 新しい実験の追加手順
1. `src/01_wifi_analyzer/main.cpp` のようにサブフォルダを作って `#include "cyd24_pins.h"` を読み込む（Wi-Fi接続が必要な場合は `include/secrets.h.example` を `include/secrets.h` にコピーして設定）。
2. `platformio.ini` 末尾にターゲットを2行追記する：
   ```ini
   [env:wifi_analyzer]
   build_src_filter = +<01_wifi_analyzer/>
   ```
3. VS Code 下部バーの環境名を `env:wifi_analyzer` に切り替えて Upload する。

### ベース設定リファレンス (`platformio.ini`)

```ini
[platformio]
default_envs = self_test

[env]
platform = espressif32@6.0.0
board = esp32dev
framework = arduino
monitor_speed = 115200
upload_speed = 921600
; アプリ容量が足りない場合は対象 [env:xxx] に以下を追記（約3MBまで利用可能）
; board_build.partitions = huge_app.csv
build_src_filter = -<*>

lib_deps =
  bodmer/TFT_eSPI@^2.5.43

build_flags =
  -DUSER_SETUP_LOADED=1
  -DILI9341_2_DRIVER=1
  -DTFT_WIDTH=240
  -DTFT_HEIGHT=320
  -DUSE_HSPI_PORT=1
  -DTFT_MISO=12
  -DTFT_MOSI=13
  -DTFT_SCLK=14
  -DTFT_CS=15
  -DTFT_DC=2
  -DTFT_RST=-1
  -DTFT_BL=27
  -DTFT_BACKLIGHT_ON=HIGH
  -DLOAD_GLCD=1
  -DLOAD_FONT2=1
  -DLOAD_FONT4=1
  -DLOAD_FONT6=1
  -DLOAD_FONT7=1
  -DLOAD_FONT8=1
  -DSMOOTH_FONT=1
  -DSPI_FREQUENCY=40000000
  -DSPI_READ_FREQUENCY=20000000
  -DTOUCH_CS=33
  -DSPI_TOUCH_FREQUENCY=2500000

[env:self_test]
build_src_filter = +<00_self_test/>
```

---

## 5. よく使う周辺機能の最小コードスニペット

### オンボード RGB LED の消灯初期化 ＆ 照度センサー（CdS）読み取り

```cpp
constexpr int LED_R = 4;
constexpr int LED_G = 16;
constexpr int LED_B = 17;
constexpr int LDR_PIN = 34;

// setup() 内: Active-Low なので HIGH で消灯初期化（放置時の赤点灯も消える）
pinMode(LED_R, OUTPUT); digitalWrite(LED_R, HIGH);
pinMode(LED_G, OUTPUT); digitalWrite(LED_G, HIGH);
pinMode(LED_B, OUTPUT); digitalWrite(LED_B, HIGH);
pinMode(LDR_PIN, INPUT);
analogSetPinAttenuation(LDR_PIN, ADC_0db); // 低電圧側の感度を上げる（明るい時=0, 暗い時=値上昇）

// 明るさ読み取り (0〜4095: 値が大きいほど暗い)
int darkLevel = analogRead(LDR_PIN);
```

### バックライトの PWM 調光（明るさ変更）

```cpp
constexpr int BL_PIN = 27;
constexpr int BL_PWM_CH = 0;

// setup() 内（tft.init() の後）
ledcSetup(BL_PWM_CH, 5000, 8);   // 5kHz, 8bit (0-255)
ledcAttachPin(BL_PIN, BL_PWM_CH);
ledcWrite(BL_PWM_CH, 180);       // 明るさ設定 (0=消灯, 255=最大)
```

### 感圧式タッチパネルの読み取り（実機キャリブレーション値確定済み）

`platformio.ini` で `-DTOUCH_CS=33` と `-DSPI_TOUCH_FREQUENCY=2500000` を有効にした上で、横向き `tft.setRotation(1)` では実測済みの以下5つの補正値をそのまま渡せばキャリブレーション画面なしで即利用できます。

```cpp
// 実機 (HW-950 / ESP32-024, setRotation(1)) で取得済みの補正値
uint16_t calData[5] = { 364, 3512, 279, 3547, 3 };
tft.setTouch(calData);

// ※縦向き (setRotation(0) 等) に変える場合のみ以下で再取得する
// tft.calibrateTouch(calData, TFT_WHITE, TFT_BLACK, 15);

// loop() 内でのタッチ座標取得（画面座標 0..319, 0..239 に変換済みで返る）
uint16_t tx = 0, ty = 0;
if (tft.getTouch(&tx, &ty)) {
  Serial.printf("Touch: x=%u, y=%u\n", tx, ty);
}
```

### 外部 I2C センサー初期化（`CN1` コネクタ利用時）

```cpp
#include <Wire.h>

// CN1 シルク: 3V3 / IO21(SDA) / IO22(SCL) / GND
Wire.begin(21, 22);
```

### microSD カードの初期化（`TF1` / VSPI 明示指定）

```cpp
#include <SPI.h>
#include <SD.h>

SPIClass sdSPI(VSPI);

// setup() 内
sdSPI.begin(18, 19, 23, 5); // SCK=18, MISO=19, MOSI=23, CS=5
if (SD.begin(5, sdSPI, 20000000)) {
  Serial.println("SD Card mounted!");
}
```

### チラつき防止の部分スプライト描画 (`TFT_eSprite`)

```cpp
TFT_eSprite spr = TFT_eSprite(&tft);

// setup() 内
spr.setColorDepth(16);
spr.createSprite(200, 40); // 更新したい領域サイズだけ確保してメモリ節約

// loop() 内
spr.fillSprite(TFT_BLACK);
spr.setTextColor(TFT_CYAN);
spr.drawString("Count: " + String(count), 0, 8, 4);
spr.pushSprite(16, 130);   // 一括転送されるためチラつかない
```

---

## 6. 3Dプリント専用ケース（`cad/`）

実機のノギス採寸（`case_size.md`）とテストプリント合わせ込み済みの **ネジなし4辺スナップフィット式フラットケース** を `Build123d`（Python CAD）で管理しています。照度センサー・RGB LED・全コネクタ・`SW1`・`BOOT`/`RST`・microSD がすべて塞がらずに使えます。

### ファイル構成
- `cad/cyd24_case.py`：共通パラメトリック設計スクリプト（実行すると以下の2フォルダ両方を一括生成）
- `cad/flat/`：**標準フラット版**（ペンホルダーなしのスリム仕様）
  - `cyd24_print_plate.stl`（表裏セット）／ `cyd24_back_shell.stl` ／ `cyd24_front_bezel.stl` ／ STEP・確認図
- `cad/with_stylus/`：**上部ペンホルダー付き版**（上側面の左右2点Cクリップで付属スタイラスを保持・ペンを外せば `SW1` 操作可）
  - `cyd24_print_plate.stl`（表裏セット）／ `cyd24_back_shell.stl` ／ `cyd24_front_bezel.stl` ／ STEP・確認図
  - ※**表ベゼル（`cyd24_front_bezel.stl`）は両バージョン完全共通**のため、裏ケースだけ差し替えて使い分け可能。

### 推奨プリント設定・CAD確認メモ
- **スライス設定目安**：積層ピッチ `0.20 mm` ／ 壁ループ `3周` ／ **サポート材：なし（OFF）** ／ PLA または PETG
- **ローカルでのモデル確認**：
  - STL の最終形状チェックはスライサーに読み込んで見るのが一番早い。
  - コード編集時に `ocp_viewer` でライブ確認する場合：
    ```bash
    # ターミナル1でビューア起動
    uv run python -m ocp_viewer
    # 起動したまま別ターミナルで実行
    uv run python cad/cyd24_case.py
    ```

