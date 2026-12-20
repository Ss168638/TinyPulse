"""Launch the TinyPulse Real-Time Python Visualiser connected to ESP8266 COM port."""

import argparse
import webbrowser
from visualizer.serial_bridge import SerialBridge
from visualizer.server import create_server


def main() -> None:
    parser = argparse.ArgumentParser(description="TinyPulse Real-Time Serial Visualiser")
    parser.add_argument("--port", default=None, help="ESP8266 serial port (e.g. COM3)")
    parser.add_argument("--baud", type=int, default=115200, help="Serial baud rate")
    parser.add_argument("--http-port", type=int, default=8765, help="Local UI port")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open UI")
    args = parser.parse_args()

    bridge = SerialBridge(args.port, args.baud)
    bridge.start()
    server = create_server(bridge, port=args.http_port)
    url = f"http://127.0.0.1:{args.http_port}"

    mode_str = f"LIVE SERIAL ({args.port} @ {args.baud})" if args.port else "INTERACTIVE DEMO"
    print(f"TinyPulse Visualiser [{mode_str}] running at {url}")
    print("Press Ctrl+C to stop.")
    if not args.no_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping TinyPulse Visualiser...")
    finally:
        bridge.stop()
        server.server_close()


if __name__ == "__main__":
    main()