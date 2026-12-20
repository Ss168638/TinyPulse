#ifndef TINYPULSE_FEATURE_EXTRACTOR_H
#define TINYPULSE_FEATURE_EXTRACTOR_H

#include <math.h>
#include "config.h"

// Detrended, median-IBI BPM estimator (immune to DC drift and single false/missed peaks)
inline float estimateStableBpm(const float* buf, int n, float sampleRateHz) {
  float ac[WINDOW_SIZE];
  float sqSum = 0.0f;
  for (int i = 0; i < n; i++) {
    int a0 = (i > 0) ? i - 1 : 0, a1 = (i < n - 1) ? i + 1 : n - 1;
    float fastAvg = (buf[a0] + buf[i] + buf[a1]) / 3.0f;
    int b0 = (i >= 12) ? i - 12 : 0, b1 = (i + 12 < n) ? i + 12 : n - 1;
    float slowSum = 0.0f;
    for (int j = b0; j <= b1; j++) slowSum += buf[j];
    ac[i] = fastAvg - (slowSum / (float)(b1 - b0 + 1));
    sqSum += ac[i] * ac[i];
  }
  float thresh = 0.6f * sqrtf(sqSum / (float)n);
  int minGap = (int)(0.40f * sampleRateHz); // 400 ms refractory (ignores dicrotic notch)
  int maxGap = (int)(1.50f * sampleRateHz); // 40 BPM floor
  int ibis[16], ibiCount = 0, lastPeak = -minGap;

  for (int i = 2; i < n - 2; i++) {
    if (ac[i] > thresh && ac[i] >= ac[i - 1] && ac[i] > ac[i + 1] && i - lastPeak >= minGap) {
      if (lastPeak >= 0 && ibiCount < 16) {
        int gap = i - lastPeak;
        if (gap >= minGap && gap <= maxGap) ibis[ibiCount++] = gap;
      }
      lastPeak = i;
    }
  }
  if (ibiCount == 0) return 0.0f;
  for (int i = 1; i < ibiCount; i++) {
    int key = ibis[i], j = i - 1;
    while (j >= 0 && ibis[j] > key) { ibis[j + 1] = ibis[j]; j--; }
    ibis[j + 1] = key;
  }
  float medIbi = (ibiCount % 2) ? (float)ibis[ibiCount / 2]
                                : 0.5f * (float)(ibis[ibiCount / 2 - 1] + ibis[ibiCount / 2]);
  return (60.0f * sampleRateHz) / medIbi;
}

// Extracts 6 lightweight PPG features identical to model/features/ppg_features.py
inline void extractPpgFeatures(const float* buf, int n, float* out,
                               float* bpmOut = nullptr,
                               float actualSampleRateHz = (float)SAMPLE_RATE_HZ) {
  float sum = 0.0f, minVal = buf[0], maxVal = buf[0];
  for (int i = 0; i < n; i++) {
    float v = buf[i];
    sum += v;
    if (v < minVal) minVal = v;
    if (v > maxVal) maxVal = v;
  }
  float meanVal = sum / (float)n;

  float sqSum = 0.0f, diffSum = 0.0f;
  int zeroCross = 0;
  for (int i = 0; i < n; i++) {
    float c = buf[i] - meanVal;
    sqSum += c * c;
    if (i > 0) {
      diffSum += fabsf(buf[i] - buf[i - 1]);
      float p = buf[i - 1] - meanVal;
      if ((p < 0.0f && c >= 0.0f) || (p >= 0.0f && c < 0.0f)) zeroCross++;
    }
  }

  float stdVal = sqrtf(sqSum / (float)n);
  float peakThresh = meanVal + 0.35f * stdVal;
  int peaks = 0, lastPeakIdx = -15;
  for (int i = 1; i < n - 1; i++) {
    if (buf[i] > peakThresh && buf[i] > buf[i - 1] && buf[i] >= buf[i + 1] && i - lastPeakIdx >= 15) {
      peaks++;
      lastPeakIdx = i;
    }
  }

  if (bpmOut != nullptr) *bpmOut = estimateStableBpm(buf, n, actualSampleRateHz);
  out[0] = meanVal;
  out[1] = stdVal;
  out[2] = maxVal - minVal;
  out[3] = (float)zeroCross / (float)(n - 1);
  out[4] = (float)peaks;
  out[5] = (diffSum / (float)(n - 1)) / (stdVal + 1e-4f);
}

#endif