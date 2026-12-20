#include <Arduino.h>
#include "config.h"
#include "sensor_reader.h"

#if USE_MAX30102
#include <Wire.h>
#include "MAX30105.h"
static MAX30105 ppgSensor;
#endif

bool initSensor() {
#if USE_MAX30102
  Wire.begin(D2, D1); // SDA=D2, SCL=D1 on NodeMCU
  if (!ppgSensor.begin(Wire, I2C_SPEED_FAST)) {
    return false;
  }
  ppgSensor.setup(0x1F, 4, 2, 200, 411, 4096);
  return true;
#else
  pinMode(ANALOG_PIN, INPUT);
  return true;
#endif
}

float readPpgSample() {
#if USE_MAX30102
  return (float)ppgSensor.getIR();
#else
  return (float)analogRead(ANALOG_PIN);
#endif
}
