#ifndef MODEL_WEIGHTS_H
#define MODEL_WEIGHTS_H
// Auto-generated TinyPulse Random Forest (0=NO_FINGER, 1=VALID_PULSE, 2=MOTION_NOISE)

static inline int tree_0(const float* f) {
  if (f[0] <= 102493.31250f) {
    if (f[1] <= 7380.67215f) {
      if (f[4] <= 7.10000f) {
        return 0;
      } else {
        return 0;
      }
    } else {
      return 2;
    }
  } else {
    return 1;
  }
}

static inline int tree_1(const float* f) {
  if (f[2] <= 42693.45455f) {
    if (f[0] <= 60868.51598f) {
      return 0;
    } else {
      return 1;
    }
  } else {
    return 2;
  }
}

static inline int tree_2(const float* f) {
  if (f[5] <= 0.96664f) {
    if (f[0] <= 81573.18466f) {
      if (f[5] <= 0.05572f) {
        return 0;
      } else {
        if (f[0] <= 54651.14382f) {
          return 2;
        } else {
          return 2;
        }
      }
    } else {
      if (f[1] <= 376.10462f) {
        return 1;
      } else {
        return 1;
      }
    }
  } else {
    return 0;
  }
}

static inline int tree_3(const float* f) {
  if (f[0] <= 28676.45653f) {
    return 0;
  } else {
    if (f[2] <= 36140.26364f) {
      return 1;
    } else {
      return 2;
    }
  }
}

static inline int tree_4(const float* f) {
  if (f[2] <= 9662.78182f) {
    if (f[0] <= 102492.28828f) {
      if (f[5] <= 0.39891f) {
        if (f[5] <= 0.00479f) {
          return 1;
        } else {
          return 0;
        }
      } else {
        return 0;
      }
    } else {
      return 1;
    }
  } else {
    return 2;
  }
}

static inline int tree_5(const float* f) {
  if (f[0] <= 56602.26705f) {
    if (f[1] <= 8.65432f) {
      return 0;
    } else {
      return 2;
    }
  } else {
    if (f[5] <= 0.17841f) {
      if (f[3] <= 0.00403f) {
        return 1;
      } else {
        return 2;
      }
    } else {
      if (f[1] <= 13697.71351f) {
        return 1;
      } else {
        return 2;
      }
    }
  }
}

static inline int tree_6(const float* f) {
  if (f[5] <= 0.36432f) {
    if (f[0] <= 94191.37074f) {
      if (f[5] <= 0.07328f) {
        return 0;
      } else {
        return 2;
      }
    } else {
      return 1;
    }
  } else {
    if (f[3] <= 0.36443f) {
      return 0;
    } else {
      return 0;
    }
  }
}

inline int predict_signal_quality(const float* f) {
  int votes[3] = {0};
  votes[tree_0(f)]++;
  votes[tree_1(f)]++;
  votes[tree_2(f)]++;
  votes[tree_3(f)]++;
  votes[tree_4(f)]++;
  votes[tree_5(f)]++;
  votes[tree_6(f)]++;
  int bestClass = 0;
  for (int c = 1; c < 3; c++) {
    if (votes[c] > votes[bestClass]) bestClass = c;
  }
  return bestClass;
}
#endif
