"""Background pyserial reader streaming live ESP8266 PPG samples and telemetry."""

import json
import queue
import threading
import time


class SerialBridge:
    def __init__(self, port: str | None, baud: int = 115200):
        self.port = port
        self.baud = baud
        self.connected = False
        self.subscribers: list[queue.Queue] = []
        self._lock = threading.Lock()
        self._stop = threading.Event()

    def subscribe(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=200)
        with self._lock:
            self.subscribers.append(q)
        q.put(json.dumps({"type": "status", "connected": self.connected, "port": self.port or ""}))
        return q

    def unsubscribe(self, q: queue.Queue) -> None:
        with self._lock:
            if q in self.subscribers:
                self.subscribers.remove(q)

    def _broadcast(self, payload: dict) -> None:
        msg = json.dumps(payload)
        with self._lock:
            for q in list(self.subscribers):
                try:
                    q.put_nowait(msg)
                except queue.Full:
                    pass

    def start(self) -> None:
        if not self.port:
            return
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        import serial

        while not self._stop.is_set():
            try:
                with serial.Serial(self.port, self.baud, timeout=1) as ser:
                    self.connected = True
                    self._broadcast({"type": "status", "connected": True, "port": self.port})
                    while not self._stop.is_set():
                        raw = ser.readline().decode("utf-8", errors="ignore").strip()
                        if raw.startswith("S,"):
                            try:
                                self._broadcast({"type": "sample", "value": float(raw[2:])})
                            except ValueError:
                                pass
                        elif raw.startswith("Q,"):
                            parts = raw.split(",")
                            if len(parts) >= 4:
                                try:
                                    bpm = float(parts[4]) if len(parts) >= 5 else 0.0
                                    self._broadcast({
                                        "type": "telemetry",
                                        "cls": int(parts[1]),
                                        "infer_us": int(parts[2]),
                                        "heap": int(parts[3]),
                                        "bpm": bpm,
                                    })
                                except ValueError:
                                    pass
            except Exception as exc:
                self.connected = False
                self._broadcast({"type": "status", "connected": False, "port": self.port})
                print(f"[SerialBridge] Waiting for {self.port}: {exc}")
                time.sleep(2.0)