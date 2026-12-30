"""
Lab 1: Architecting Latency Hiding (Client-Server Split)
HTTP Server mo phong form dang ky phia Server voi do tre mang WAN gia lap.
Chi su dung thu vien chuan Python 3.
"""

import argparse
import json
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def validate_registration(data: dict) -> list[str]:
    """Kiem tra dinh dang du lieu dang ky phia Server."""
    errors = []
    username = str(data.get("username", "")).strip()
    email = str(data.get("email", "")).strip()
    password = str(data.get("password", ""))
    phone = str(data.get("phone", "")).strip()

    if not re.match(r"^[a-zA-Z0-9_]{4,20}$", username):
        errors.append("Username phai dai 4-20 ky tu (chu, so, '_').")
    if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email):
        errors.append("Email khong dung dinh dang.")
    if len(password) < 8 or not re.search(r"[A-Z]", password) or not re.search(r"[0-9]", password):
        errors.append("Password phai >= 8 ky tu, co it nhat 1 chu hoa va 1 chu so.")
    if not re.match(r"^0\d{9}$", phone):
        errors.append("So dien thoai phai gom 10 chu so, bat dau bang 0.")
    return errors


class RegistrationState:
    def __init__(self, wan_delay_ms: int = 800):
        self.wan_delay_ms = wan_delay_ms
        self.registered_users: set[str] = {"admin_01"}
        self.lock = threading.Lock()


def process_register_request(state: RegistrationState, data: dict) -> tuple[int, dict]:
    """Xu ly logic dang ky phia Server (bao gom mo phong do tre WAN)."""
    if state.wan_delay_ms > 0:
        time.sleep(state.wan_delay_ms / 1000.0)

    t_start = time.perf_counter()
    errors = validate_registration(data)
    username = str(data.get("username", "")).strip()

    if not errors:
        with state.lock:
            if username in state.registered_users:
                errors.append(f"Username '{username}' da ton tai (kiem tra trang thai tai Server).")
            else:
                state.registered_users.add(username)

    proc_ms = (time.perf_counter() - t_start) * 1000.0

    if errors:
        print(f"[SERVER] REJECT username='{username}' | WAN_RTT={state.wan_delay_ms}ms | reason='{errors[0]}'")
        return 400, {
            "ok": False,
            "errors": errors,
            "simulated_wan_rtt_ms": state.wan_delay_ms,
            "server_validation_ms": round(proc_ms, 3),
        }

    print(f"[SERVER] ACCEPT username='{username}' | WAN_RTT={state.wan_delay_ms}ms")
    return 201, {
        "ok": True,
        "message": f"Dang ky thanh cong tai khoan '{username}'.",
        "simulated_wan_rtt_ms": state.wan_delay_ms,
        "server_validation_ms": round(proc_ms, 3),
    }


def make_handler(state: RegistrationState):
    class LatencyHidingHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            # Giu log terminal gon gang, ro rang
            pass

        def _send_json(self, code: int, payload: dict):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                html_path = os.path.join(BASE_DIR, "index.html")
                with open(html_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            else:
                self._send_json(404, {"ok": False, "errors": ["Not found"]})

        def do_POST(self):
            if self.path != "/register":
                self._send_json(404, {"ok": False, "errors": ["Unknown endpoint"]})
                return

            raw_len = self.headers.get("Content-Length", "0")
            try:
                length = int(raw_len)
            except ValueError:
                self._send_json(400, {"ok": False, "errors": ["Content-Length khong hop le."]})
                return
            if length < 0 or length > 1024 * 1024:
                self._send_json(400, {"ok": False, "errors": ["Kich thuoc request vuot gioi han."]})
                return
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception:
                self._send_json(400, {"ok": False, "errors": ["JSON khong hop le."]})
                return

            code, payload = process_register_request(state, data)
            self._send_json(code, payload)

    return LatencyHidingHandler


def create_server(host: str = "127.0.0.1", port: int = 8000, wan_delay_ms: int = 800):
    state = RegistrationState(wan_delay_ms=wan_delay_ms)
    server = ThreadingHTTPServer((host, port), make_handler(state))
    return server, state


def main():
    parser = argparse.ArgumentParser(description="Lab 1 - Architecting Latency Hiding Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host lang nghe (mac dinh 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port HTTP (mac dinh 8000)")
    parser.add_argument("--delay", type=int, default=800, help="Do tre mang WAN gia lap tinh bang ms (mac dinh 800)")
    args = parser.parse_args()

    server, _ = create_server(args.host, args.port, args.delay)
    print("=================================================================")
    print("  LAB 1: ARCHITECTING LATENCY HIDING (CLIENT-SERVER SPLIT)")
    print(f"  Server URL : http://{args.host}:{args.port}")
    print(f"  WAN Delay  : {args.delay} ms (Round-Trip gia lap)")
    print("  Nhan Ctrl+C de dung server.")
    print("=================================================================")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[SERVER] Da dung.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
