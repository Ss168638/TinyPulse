#include <Arduino.h>
#include "config.h"
#include "sensor_reader.h"
#include "oled_display.h"
#include "feature_extractor.h"
#include "model_weights.h"
#include "modes.h"

static float sampleBuffer[WINDOW_SIZE];
static int sampleIndex = 0;
static unsigned long lastSampleMs = 0;
static unsigned long windowStartMs = 0;
static float smoothedBpm = 0.0f;

static const char* labelName(int cls) {
  if (cls == 0) return "NO_FINGER";
  if (cls == 1) return "VALID_PULSE";
  return "MOTION_NOISE";
}

static const char* oledLabel(int cls) {
  if (cls == 0) return "NO FINGER";
  if (cls == 1) return "VALID PPG";
  return "NOISE!";
}

void setupInference() {
#if !USE_OLED_DISPLAY
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, HIGH);
#endif
  Serial.println("TinyPulse ESP8266 Signal Quality Classifier Ready");
}

void loopInference() {
  unsigned long now = millis();
  if (now - lastSampleMs < SAMPLE_INTERVAL_MS) return;
  lastSampleMs = now;

  if (sampleIndex == 0) windowStartMs = now;
  float sample = readPpgSample();
  sampleBuffer[sampleIndex++] = sample;

  Serial.print("S,");
  Serial.println(sample, 1);

  if (sampleIndex >= WINDOW_SIZE) {
    unsigned long elapsedMs = millis() - windowStartMs;
    float actualHz = (elapsedMs > 0) ? ((float)(WINDOW_SIZE - 1) * 1000.0f / (float)elapsedMs) : (float)SAMPLE_RATE_HZ;

    float features[NUM_FEATURES];
    float windowBpm = 0.0f;
    unsigned long t0 = micros();
    extractPpgFeatures(sampleBuffer, WINDOW_SIZE, features, &windowBpm, actualHz);
    int pred = predict_signal_quality(features);
    unsigned long inferUs = micros() - t0;
    uint32_t heap = ESP.getFreeHeap();

    if (pred == 1) {
      if (windowBpm > 0.0f) {
        if (smoothedBpm <= 0.0f) {
          smoothedBpm = windowBpm;
        } else {
          float delta = windowBpm - smoothedBpm;
          if (delta > 20.0f) delta = 20.0f;
          if (delta < -20.0f) delta = -20.0f;
          smoothedBpm += 0.25f * delta;
        }
      }
    } else {
      smoothedBpm = 0.0f;
    }

#if !USE_OLED_DISPLAY
    digitalWrite(LED_BUILTIN, pred == 1 ? LOW : HIGH);
#endif
#if USE_OLED_DISPLAY
    showOledInference(oledLabel(pred), inferUs, heap, smoothedBpm);
#endif

    Serial.print("Q,");
    Serial.print(pred);
    Serial.print(',');
    Serial.print(inferUs);
    Serial.print(',');
    Serial.print(heap);
    Serial.print(',');
    Serial.println(smoothedBpm, 1);

    Serial.print("Quality: ");
    Serial.print(labelName(pred));
    Serial.print(" | HR: ");
    Serial.print(smoothedBpm, 1);
    Serial.print(" BPM | Infer: ");
    Serial.print(inferUs);
    Serial.print(" us | FreeHeap: ");
    Serial.print(heap);
    Serial.println(" B");

    sampleIndex = 0;
  }
}