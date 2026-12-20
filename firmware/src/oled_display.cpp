#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "config.h"
#include "oled_display.h"

static Adafruit_SSD1306 display(OLED_WIDTH, OLED_HEIGHT, &Wire, -1);
static bool oledReady = false;

static void selectOledBus() {
  Wire.begin(OLED_SDA_PIN, OLED_SCL_PIN);
}

static void restoreSensorBus() {
#if USE_MAX30102
  Wire.begin(D2, D1);
#endif
}

bool initOledDisplay() {
  selectOledBus();
  oledReady = display.begin(SSD1306_SWITCHCAPVCC, OLED_I2C_ADDR, true, false);
  if (oledReady) {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.display();
  }
  restoreSensorBus();
  return oledReady;
}

void showOledBoot() {
  if (!oledReady) return;
  selectOledBus();
  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(10, 14);
  display.println("TinyPulse");
  display.setTextSize(1);
  display.setCursor(10, 40);
  display.println("ESP8266 TinyML Ready");
  display.display();
  restoreSensorBus();
}

void showOledInference(const char* label, unsigned long inferUs, uint32_t freeHeap, float bpm) {
  if (!oledReady) return;
  selectOledBus();
  display.clearDisplay();

  // Top header bar
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("TinyPulse");
  display.setCursor(74, 0);
  display.print(inferUs / 1000.0f, 2);
  display.print("ms");
  display.drawLine(0, 10, 127, 10, SSD1306_WHITE);

  // Main predicted class
  display.setTextSize(2);
  display.setCursor(0, 13);
  display.println(label);

  // Heart rate readout
  display.setCursor(0, 32);
  if (bpm > 0.0f) {
    display.print("HR:");
    display.print((int)(bpm + 0.5f));
    display.print(" BPM");
  } else {
    display.print("HR: -- BPM");
  }

  // Bottom telemetry bar
  display.drawLine(0, 51, 127, 51, SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 54);
  display.print("Heap: ");
  display.print(freeHeap / 1024);
  display.print(" KB  50Hz");

  display.display();
  restoreSensorBus();
}