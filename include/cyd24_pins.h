#pragma once
#include <Arduino.h>

// =============================================================================
// CYD 2.4 (HW-950 / ESP32-024) 実機確認済み共通ピン定義・補正値
// =============================================================================

// オンボード RGB LED (Active-Low: LOW=点灯, HIGH=消灯)
constexpr int PIN_LED_R = 4;
constexpr int PIN_LED_G = 16;
constexpr int PIN_LED_B = 17;

// センサー・バックライト・オーディオ・ボタン
constexpr int PIN_LDR   = 34;   // 照度センサー (ADC1_CH6: 明るい=0, 暗い=値上昇)
constexpr int PIN_BL    = 27;   // LCDバックライト (HIGHで点灯)
constexpr int PIN_SPK   = 26;   // スピーカーアンプ入力 (DAC2)
constexpr int PIN_T_IRQ = 36;   // タッチ割り込み (XPT2046, 押下時LOW)
constexpr int PIN_BOOT  = 0;    // 裏面BOOTボタン (押下時LOW)

// microSD スロット (VSPI)
constexpr int PIN_SD_CS   = 5;
constexpr int PIN_SD_SCLK = 18;
constexpr int PIN_SD_MISO = 19;
constexpr int PIN_SD_MOSI = 23;

// 外部拡張コネクタ (CN1 / P3)
constexpr int PIN_I2C_SDA = 21;
constexpr int PIN_I2C_SCL = 22;
constexpr int PIN_EXT_IN  = 35; // P3のみ (入力専用・内部プルアップなし)

// 実機キャリブレーション済みタッチ補正値 (横向き tft.setRotation(1) 用)
constexpr uint16_t CYD24_TOUCH_CAL_ROT1[5] = { 364, 3512, 279, 3547, 3 };

// RGB LED 消灯・スピーカー無音化・LDR感度設定の共通初期化
inline void cyd24InitBasePins() {
  pinMode(PIN_LED_R, OUTPUT); digitalWrite(PIN_LED_R, HIGH);
  pinMode(PIN_LED_G, OUTPUT); digitalWrite(PIN_LED_G, HIGH);
  pinMode(PIN_LED_B, OUTPUT); digitalWrite(PIN_LED_B, HIGH);

  pinMode(PIN_SPK, OUTPUT);   digitalWrite(PIN_SPK, LOW);

  pinMode(PIN_LDR, INPUT);
  analogSetPinAttenuation(PIN_LDR, ADC_0db);

  pinMode(PIN_T_IRQ, INPUT);
  pinMode(PIN_BOOT, INPUT_PULLUP);
}
