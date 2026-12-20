#include <Arduino.h>
#include "config.h"
#include "sensor_reader.h"
#include "modes.h"

static unsigned long lastSampleMs = 0;

void setupCollector() {
  Serial.println("timestamp_ms,ppg_value");
}

void loopCollector() {
  unsigned long now = millis();
  if (now - lastSampleMs >= SAMPLE_INTERVAL_MS) {
    lastSampleMs = now;
    float sample = readPpgSample();
    Serial.print(now);
    Serial.print(',');
    Serial.println(sample, 2);
  }
}
