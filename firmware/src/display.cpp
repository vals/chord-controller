// 128x32 SSD1306. The picture is drawn into RAM when something changed and
// then sent one 8-pixel band per loop pass, so a redraw never blocks the
// loop for more than a few milliseconds.
#include <U8g2lib.h>
#include <Wire.h>

#include "config.h"
#include "hw.h"

static U8G2_SSD1306_128X32_UNIVISION_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);

static cc::DisplayModel shown;
static int shownBattery = -2;
static int8_t bandsLeft = 0;
static uint64_t lastDraw = 0;
static bool asleep = false;

void displayBegin() {
  oled.setI2CAddress(OLED_I2C_ADDRESS << 1);
  oled.setBusClock(I2C_HZ);
  oled.begin();
  if (OLED_FLIP_180) oled.setDisplayRotation(U8G2_R2);
  oled.clearBuffer();
  oled.sendBuffer();
  memset(&shown, 0xFF, sizeof(shown));
}

void displaySleep(bool sleep) {
  if (sleep == asleep) return;
  asleep = sleep;
  oled.setPowerSave(sleep ? 1 : 0);
}

static void drawRight(int y, const char* text) {
  oled.drawStr(128 - oled.getStrWidth(text), y, text);
}

static void draw(const cc::DisplayModel& m, int battery) {
  char buf[24];
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x10_tf);

  if (m.menuOpen) {
    oled.drawStr(0, 8, m.menuLabel);
    oled.setFont(u8g2_font_helvB12_tf);
    oled.drawStr(0, 30, m.menuValue);
    return;
  }

  // Top line: key and scale, play mode, octave, battery.
  snprintf(buf, sizeof(buf), "%s %s", m.key, m.scale);
  oled.drawStr(0, 8, buf);
  oled.drawStr(50, 8, m.playMode == cc::MODE_LATCH ? "LATCH" : "HOLD");
  if (m.octave) {
    snprintf(buf, sizeof(buf), "%+d", m.octave);
    oled.drawStr(86, 8, buf);
  }
  if (battery >= 0) {
    snprintf(buf, sizeof(buf), "%d%%", battery);
    drawRight(8, buf);
  }

  // Bottom right: transport and tempo.
  const char* state = "";
  switch (m.transport) {
    case cc::T_ARMED: state = "ARM"; break;
    case cc::T_COUNT_IN: state = "CNT"; break;
    case cc::T_RECORDING: state = "REC"; break;
    case cc::T_PLAYING: state = "PLAY"; break;
    default: state = m.hasLoop ? "STOP" : "";
  }
  if (m.transport == cc::T_RECORDING || m.transport == cc::T_PLAYING) {
    snprintf(buf, sizeof(buf), "%s %u.%u", state, (unsigned)m.bar, (unsigned)m.beat);
  } else {
    snprintf(buf, sizeof(buf), "%s", state);
  }
  drawRight(20, buf);
  snprintf(buf, sizeof(buf), "%s%u L%u", m.externalClock ? "ext " : "", (unsigned)m.bpm,
           (unsigned)m.slot);
  drawRight(31, buf);

  // Bottom left: the chord, large.
  oled.setFont(u8g2_font_helvB12_tf);
  oled.drawStr(0, 30, keysExpanderFound() ? m.chord : "No keys!");
}

void displayService(const cc::Controller& ctl, uint64_t now, int battery) {
  if (asleep) return;
  if (bandsLeft > 0) {
    oled.updateDisplayArea(0, (uint8_t)(4 - bandsLeft), 16, 1);
    bandsLeft--;
    return;
  }
  if (now - lastDraw < 40000) return;  // at most 25 redraws a second
  cc::DisplayModel m;
  ctl.fillDisplay(m);
  if (battery == shownBattery && memcmp(&m, &shown, sizeof(m)) == 0) return;
  shown = m;
  shownBattery = battery;
  lastDraw = now;
  draw(m, battery);
  bandsLeft = 4;
}
