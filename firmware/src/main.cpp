#include <Arduino.h>
#include "config.h"
#include "sensor_reader.h"
#include "oled_display.h"
#include "modes.h"

void setup() {
  Serial.begin(SERIAL_BAUD);
  delay(200);

#if USE_OLED_DISPLAY
  if (initOledDisplay()) {
    showOledBoot();
  }
#endif

  if (!initSensor()) {
    Serial.println("ERROR: Sensor init failed. Check wiring.");
    while (true) {
      delay(500);
    }
  }

#ifdef MODE_COLLECTOR
  setupCollector();
#else
  setupInference();
#endif
}

void loop() {
#ifdef MODE_COLLECTOR
  loopCollector();
#else
  loopInference();
#endif
}