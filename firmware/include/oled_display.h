#ifndef TINYPULSE_OLED_DISPLAY_H
#define TINYPULSE_OLED_DISPLAY_H

bool initOledDisplay();
void showOledBoot();
void showOledInference(const char* label, unsigned long inferUs, uint32_t freeHeap, float bpm);

#endif