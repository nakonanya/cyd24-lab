#include <Arduino.h>
#include <TFT_eSPI.h>
#include <WiFi.h>

// ピン定義 (HW-950 / ESP32-024)
constexpr int PIN_LED_R = 4;    // Active-Low
constexpr int PIN_LED_G = 16;   // Active-Low
constexpr int PIN_LED_B = 17;   // Active-Low
constexpr int PIN_LDR   = 34;   // 照度センサー (ADC1_CH6)
constexpr int PIN_BL    = 27;   // バックライト (HIGHで点灯)
constexpr int PIN_T_IRQ = 36;   // タッチ割り込み (押下時LOW)
constexpr int PIN_BOOT  = 0;    // BOOTボタン (押下時LOW)

constexpr int BL_PWM_CH = 0;

TFT_eSPI tft = TFT_eSPI();

uint16_t calData[5] = {300, 3400, 300, 3400, 0};
bool calValid = false;

int wifiApCount = -1;
int wifiBestRssi = -100;

int ldrMin = 4095;
int ldrMax = 0;

int ledState = 0; // 0:OFF, 1:RED, 2:GREEN, 3:BLUE
const uint8_t blLevels[3] = {255, 100, 30};
const char* blLabels[3] = {"100%", "40%", "12%"};
int blIdx = 0;

unsigned long lastSensorUpdate = 0;
unsigned long lastSerialReport = 0;
unsigned long lastBtnTouch = 0;

void setRgbLed(int state) {
  digitalWrite(PIN_LED_R, (state == 1) ? LOW : HIGH);
  digitalWrite(PIN_LED_G, (state == 2) ? LOW : HIGH);
  digitalWrite(PIN_LED_B, (state == 3) ? LOW : HIGH);
}

bool readValidTouchRaw(uint16_t* x, uint16_t* y, uint16_t threshold = 180) {
  uint16_t x1 = 0, y1 = 0, x2 = 0, y2 = 0;
  uint16_t z1 = 1, z2 = 0;
  while (z1 > z2) {
    z2 = z1;
    z1 = tft.getTouchRawZ();
    delay(1);
  }
  if (z1 <= threshold) return false;
  tft.getTouchRaw(&x1, &y1);
  delay(1);
  if (tft.getTouchRawZ() <= threshold) return false;
  delay(2);
  tft.getTouchRaw(&x2, &y2);
  if (abs((int)x1 - (int)x2) > 20) return false;
  if (abs((int)y1 - (int)y2) > 20) return false;
  *x = x1;
  *y = y1;
  return true;
}

void drawCornerArrow(int corner, uint16_t color) {
  const int sz = 16;
  const int w = tft.width();
  const int h = tft.height();
  switch (corner) {
    case 0: // 左上
      tft.drawLine(0, 0, 0, sz, color);
      tft.drawLine(0, 0, sz, 0, color);
      tft.drawLine(0, 0, sz, sz, color);
      break;
    case 1: // 左下
      tft.drawLine(0, h - sz - 1, 0, h - 1, color);
      tft.drawLine(0, h - 1, sz, h - 1, color);
      tft.drawLine(sz, h - sz - 1, 0, h - 1, color);
      break;
    case 2: // 右上
      tft.drawLine(w - sz - 1, 0, w - 1, 0, color);
      tft.drawLine(w - 1, 0, w - 1, sz, color);
      tft.drawLine(w - sz - 1, sz, w - 1, 0, color);
      break;
    case 3: // 右下
      tft.drawLine(w - sz - 1, h - 1, w - 1, h - 1, color);
      tft.drawLine(w - 1, h - sz - 1, w - 1, h - 1, color);
      tft.drawLine(w - sz - 1, h - sz - 1, w - 1, h - 1, color);
      break;
  }
}

// TFT_eSPI::calibrateTouch 互換の4隅キャリブレーション（BOOTボタンでスキップ可能・離し待ち付き）
bool runTouchCalibration(uint16_t* outCal) {
  tft.fillScreen(TFT_BLACK);
  tft.setTextDatum(MC_DATUM);
  tft.setTextColor(TFT_YELLOW, TFT_BLACK);
  tft.drawString("TOUCH CALIBRATION", 160, 75, 4);
  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  tft.drawString("Touch corner arrow with stylus", 160, 110, 2);
  tft.setTextColor(TFT_DARKGREY, TFT_BLACK);
  tft.drawString("(Press BOOT button on back to skip)", 160, 190, 2);

  const char* cornerNames[4] = {
    "1/4: TOP-LEFT",
    "2/4: BOTTOM-LEFT",
    "3/4: TOP-RIGHT",
    "4/4: BOTTOM-RIGHT"
  };

  int32_t values[8] = {0};

  // 開始前にタッチが離れていることを確認
  while (tft.getTouchRawZ() > 100) {
    if (digitalRead(PIN_BOOT) == LOW) {
      tft.setTextDatum(TL_DATUM);
      return false;
    }
    delay(10);
  }

  for (int i = 0; i < 4; i++) {
    for (int c = 0; c < 4; c++) {
      drawCornerArrow(c, (c == i) ? TFT_MAGENTA : TFT_BLACK);
    }

    tft.setTextColor(TFT_CYAN, TFT_BLACK);
    tft.drawString("   " + String(cornerNames[i]) + "   ", 160, 138, 2);

    int collected = 0;
    while (collected < 8) {
      if (digitalRead(PIN_BOOT) == LOW) {
        delay(200);
        tft.setTextDatum(TL_DATUM);
        return false;
      }

      uint16_t z = tft.getTouchRawZ();
      int irq = digitalRead(PIN_T_IRQ);
      tft.setTextColor(TFT_LIGHTGREY, TFT_BLACK);
      char buf[48];
      snprintf(buf, sizeof(buf), "   RawZ:%4u  IRQ(36):%s   ", z, (irq == LOW) ? "LOW " : "HIGH");
      tft.drawString(buf, 160, 162, 2);

      uint16_t rx = 0, ry = 0;
      if (readValidTouchRaw(&rx, &ry, 180)) {
        values[i * 2]     += rx;
        values[i * 2 + 1] += ry;
        collected++;
      }
      delay(5);
    }

    values[i * 2]     /= 8;
    values[i * 2 + 1] /= 8;

    drawCornerArrow(i, TFT_GREEN);
    tft.setTextColor(TFT_GREEN, TFT_BLACK);
    tft.drawString("       OK! Release stylus       ", 160, 138, 2);

    // ペンを離すまで待つ（連続誤判定防止）
    unsigned long releaseStart = millis();
    while (millis() - releaseStart < 200) {
      if (tft.getTouchRawZ() > 100) {
        releaseStart = millis();
      }
      delay(10);
    }
  }

  bool cal_rotate = false;
  int32_t cal_x0, cal_x1, cal_y0, cal_y1;
  if (abs(values[0] - values[2]) > abs(values[1] - values[3])) {
    cal_rotate = true;
    cal_x0 = (values[1] + values[3]) / 2;
    cal_x1 = (values[5] + values[7]) / 2;
    cal_y0 = (values[0] + values[4]) / 2;
    cal_y1 = (values[2] + values[6]) / 2;
  } else {
    cal_x0 = (values[0] + values[2]) / 2;
    cal_x1 = (values[4] + values[6]) / 2;
    cal_y0 = (values[1] + values[5]) / 2;
    cal_y1 = (values[3] + values[7]) / 2;
  }

  bool cal_inv_x = false;
  if (cal_x0 > cal_x1) {
    int32_t t = cal_x0; cal_x0 = cal_x1; cal_x1 = t;
    cal_inv_x = true;
  }
  bool cal_inv_y = false;
  if (cal_y0 > cal_y1) {
    int32_t t = cal_y0; cal_y0 = cal_y1; cal_y1 = t;
    cal_inv_y = true;
  }

  cal_x1 -= cal_x0;
  cal_y1 -= cal_y0;
  if (cal_x0 <= 0) cal_x0 = 1;
  if (cal_x1 <= 0) cal_x1 = 1;
  if (cal_y0 <= 0) cal_y0 = 1;
  if (cal_y1 <= 0) cal_y1 = 1;

  outCal[0] = (uint16_t)cal_x0;
  outCal[1] = (uint16_t)cal_x1;
  outCal[2] = (uint16_t)cal_y0;
  outCal[3] = (uint16_t)cal_y1;
  outCal[4] = (uint16_t)((cal_rotate ? 1 : 0) | (cal_inv_x ? 2 : 0) | (cal_inv_y ? 4 : 0));

  tft.setTouch(outCal);
  tft.setTextDatum(TL_DATUM);

  Serial.printf("\n=== TOUCH CALIBRATION RESULT ===\n");
  Serial.printf("uint16_t calData[5] = { %u, %u, %u, %u, %u };\n",
                outCal[0], outCal[1], outCal[2], outCal[3], outCal[4]);
  Serial.printf("================================\n\n");
  return true;
}

void drawButtons() {
  const char* ledLabels[4] = {"LED:OFF", "LED:RED", "LED:GRN", "LED:BLU"};
  const uint16_t ledColors[4] = {TFT_DARKGREY, TFT_RED, TFT_DARKGREEN, TFT_BLUE};

  tft.setTextDatum(MC_DATUM);

  // [0..79] LED切替
  tft.fillRoundRect(2, 206, 76, 32, 4, ledColors[ledState]);
  tft.drawRoundRect(2, 206, 76, 32, 4, TFT_WHITE);
  tft.setTextColor(TFT_WHITE);
  tft.drawString(ledLabels[ledState], 40, 222, 2);

  // [80..159] バックライト輝度
  tft.fillRoundRect(82, 206, 76, 32, 4, TFT_NAVY);
  tft.drawRoundRect(82, 206, 76, 32, 4, TFT_WHITE);
  tft.drawString(String("BL:") + blLabels[blIdx], 120, 222, 2);

  // [160..239] 描画クリア
  tft.fillRoundRect(162, 206, 76, 32, 4, TFT_DARKCYAN);
  tft.drawRoundRect(162, 206, 76, 32, 4, TFT_WHITE);
  tft.drawString("CLEAR", 200, 222, 2);

  // [240..319] 再キャリブレーション
  tft.fillRoundRect(242, 206, 76, 32, 4, TFT_MAROON);
  tft.drawRoundRect(242, 206, 76, 32, 4, TFT_WHITE);
  tft.drawString("RE-CAL", 280, 222, 2);

  tft.setTextDatum(TL_DATUM);
}

void drawMainScreen() {
  tft.fillScreen(TFT_BLACK);

  // ヘッダー情報欄 (y = 0..88)
  tft.setTextColor(TFT_GREEN, TFT_BLACK);
  char calBuf[64];
  if (calValid) {
    snprintf(calBuf, sizeof(calBuf), "calData: {%u, %u, %u, %u, %u}",
             calData[0], calData[1], calData[2], calData[3], calData[4]);
  } else {
    snprintf(calBuf, sizeof(calBuf), "calData: (skipped - tap RE-CAL)");
  }
  tft.drawString(calBuf, 6, 4, 2);

  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  char wifiBuf[64];
  if (wifiApCount >= 0) {
    snprintf(wifiBuf, sizeof(wifiBuf), "Wi-Fi 2.4G: %d APs (best %d dBm)", wifiApCount, wifiBestRssi);
  } else {
    snprintf(wifiBuf, sizeof(wifiBuf), "Wi-Fi 2.4G: scan failed");
  }
  tft.drawString(wifiBuf, 6, 24, 2);

  // お絵かきテスト枠 (y = 90..202)
  tft.drawRect(0, 90, 320, 112, TFT_DARKGREY);
  tft.setTextColor(TFT_DARKGREY, TFT_BLACK);
  tft.drawString("Draw here with stylus", 86, 138, 2);

  drawButtons();
}

void setup() {
  Serial.begin(115200);

  // RGB LED 消灯初期化 (Active-Low)
  pinMode(PIN_LED_R, OUTPUT); digitalWrite(PIN_LED_R, HIGH);
  pinMode(PIN_LED_G, OUTPUT); digitalWrite(PIN_LED_G, HIGH);
  pinMode(PIN_LED_B, OUTPUT); digitalWrite(PIN_LED_B, HIGH);

  // 入力ピン初期化
  pinMode(PIN_LDR, INPUT);
  analogSetPinAttenuation(PIN_LDR, ADC_0db); // 低電圧域(薄暗い時)の感度を約3倍に引き上げ
  pinMode(PIN_T_IRQ, INPUT);
  pinMode(PIN_BOOT, INPUT_PULLUP);

  // スピーカー待機ノイズ防止
  pinMode(26, OUTPUT);
  digitalWrite(26, LOW);

  tft.init();
  tft.setRotation(1);
  tft.fillScreen(TFT_BLACK);

  // バックライトPWM初期化 (GPIO 27)
  ledcSetup(BL_PWM_CH, 5000, 8);
  ledcAttachPin(PIN_BL, BL_PWM_CH);
  ledcWrite(BL_PWM_CH, blLevels[blIdx]);

  // 起動時にRGB LEDを R -> G -> B -> OFF と一瞬テスト点灯
  tft.setTextColor(TFT_CYAN, TFT_BLACK);
  tft.drawString("Self-Test: RGB LED & Wi-Fi Scan...", 16, 20, 2);
  for (int s = 1; s <= 3; s++) {
    setRgbLed(s);
    delay(220);
  }
  setRgbLed(0);

  // Wi-Fi 2.4GHz 電波スキャン（接続不要で無線回路とアンテナを確認）
  WiFi.mode(WIFI_STA);
  WiFi.disconnect(true);
  delay(100);
  int n = WiFi.scanNetworks(false, true);
  wifiApCount = n;
  wifiBestRssi = -100;
  for (int i = 0; i < n; i++) {
    int rssi = WiFi.RSSI(i);
    if (rssi > wifiBestRssi) wifiBestRssi = rssi;
  }
  Serial.printf("Wi-Fi Scan: %d APs found (best RSSI: %d dBm)\n", wifiApCount, wifiBestRssi);
  WiFi.scanDelete();
  WiFi.mode(WIFI_OFF);

  // 4隅タッチキャリブレーション実行
  calValid = runTouchCalibration(calData);

  // メイン診断画面描画
  ldrMin = 4095;
  ldrMax = 0;
  drawMainScreen();
}

void loop() {
  unsigned long now = millis();

  // 照度センサー更新 (200ms周期)
  if (now - lastSensorUpdate >= 200) {
    lastSensorUpdate = now;
    int ldr = analogRead(PIN_LDR);
    if (ldr < ldrMin) ldrMin = ldr;
    if (ldr > ldrMax) ldrMax = ldr;

    char ldrBuf[64];
    snprintf(ldrBuf, sizeof(ldrBuf), "LDR(34): %4d  (min:%4d max:%4d)   ", ldr, ldrMin, ldrMax);
    tft.setTextColor(TFT_YELLOW, TFT_BLACK);
    tft.drawString(ldrBuf, 6, 44, 2);
  }

  // タッチ読み取り
  uint16_t tx = 0, ty = 0;
  uint16_t rawZ = tft.getTouchRawZ();
  if (tft.getTouch(&tx, &ty)) {
    char tBuf[64];
    snprintf(tBuf, sizeof(tBuf), "Touch: x=%3u y=%3u (Z=%4u)      ", tx, ty, rawZ);
    tft.setTextColor(TFT_CYAN, TFT_BLACK);
    tft.drawString(tBuf, 6, 64, 2);

    // お絵かき領域内なら点を描画
    if (ty >= 92 && ty <= 200 && tx >= 2 && tx <= 317) {
      tft.fillCircle(tx, ty, 2, TFT_CYAN);
    }

    // 下部ボタン領域 (y >= 206)
    if (ty >= 206 && (now - lastBtnTouch > 300)) {
      lastBtnTouch = now;
      if (tx < 80) {
        ledState = (ledState + 1) % 4;
        setRgbLed(ledState);
        drawButtons();
      } else if (tx < 160) {
        blIdx = (blIdx + 1) % 3;
        ledcWrite(BL_PWM_CH, blLevels[blIdx]);
        drawButtons();
      } else if (tx < 240) {
        tft.fillRect(1, 91, 318, 110, TFT_BLACK);
      } else {
        calValid = runTouchCalibration(calData);
        drawMainScreen();
      }
    }
  }

  // 5秒おきにシリアルへ計測サマリーを出力
  if (now - lastSerialReport >= 5000) {
    lastSerialReport = now;
    Serial.printf("[Report] calData={%u, %u, %u, %u, %u} valid=%d | LDR=%d (min=%d, max=%d) | WiFi=%d APs (%d dBm)\n",
                  calData[0], calData[1], calData[2], calData[3], calData[4],
                  calValid ? 1 : 0, analogRead(PIN_LDR), ldrMin, ldrMax, wifiApCount, wifiBestRssi);
  }
}
