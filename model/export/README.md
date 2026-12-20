# Export Module

Converts trained Python decision trees into a zero-dependency C++ header ready to
compile in PlatformIO on the ESP8266 NodeMCU.

## Files

- `export_cpp.py`: Emits inline C++ `tree_N()` functions and `predict_signal_quality()` into `firmware/include/model_weights.h`.
