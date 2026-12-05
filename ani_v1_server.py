#!/usr/bin/env python3
# Tiny v1-anisette server for AltServer-Linux (datspike).
# Serves GET / -> JSON with X-Apple-* fields. Uses Anisette.py (local provisioning).
import datetime, json, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer

LIB_CACHE = "anisette_libs.bin"   # cached Apple libs so we download once

def make_anisette():
    from anisette import Anisette
    # Reuse cached lib bundle if present, else download from Apple and save it.
    try:
        with open(LIB_CACHE, "rb") as f:
            ani = Anisette.load(f)
            print("[ani] loaded cached libs from", LIB_CACHE, flush=True)
    except (FileNotFoundError, Exception) as e:  # noqa
        print("[ani] no usable cache (%r); downloading libs from Apple..." % (e,), flush=True)
        ani = Anisette.init()
        try:
            with open(LIB_CACHE, "wb") as f:
                ani.save(f)
            print("[ani] saved libs to", LIB_CACHE, flush=True)
        except Exception as e2:
            print("[ani] could not save cache:", e2, flush=True)
    return ani

ANI = None

def v1_payload():
    data = ANI.get_data()            # dict from Anisette.py; provisions on first call
    # Pass through what it gives, then ensure the 8 fields datspike wants exist.
    now = datetime.datetime.now(datetime.timezone.utc)
    out = dict(data)
    out.setdefault("X-Apple-I-Client-Time", now.strftime("%Y-%m-%dT%H:%M:%SZ"))
    out.setdefault("X-Apple-I-TimeZone", "UTC")
    out.setdefault("X-Apple-Locale", "en_US")
    out.setdefault("X-Apple-I-MD-RINFO", "17106176")
    out.setdefault("X-Apple-I-MD-LU", data.get("X-Apple-I-MD-LU", ""))
    out.setdefault("X-Mme-Device-Id", data.get("X-Mme-Device-Id", ""))
    return out

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quieter
        pass
    def do_GET(self):
        try:
            body = json.dumps(v1_payload()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            print("[ani] 200 served anisette data", flush=True)
        except Exception as e:
            msg = ("anisette error: %r" % (e,)).encode()
            self.send_response(500)
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)
            print("[ani] 500", e, flush=True)

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 6970
    print("[ani] starting; this downloads Apple libs + provisions on first request...", flush=True)
    ANI = make_anisette()
    # Warm up once so provisioning happens at startup and we see any error immediately.
    try:
        p = v1_payload()
        print("[ani] SELFTEST ok. keys:", sorted(p), flush=True)
        print("[ani] has X-Apple-I-MD:", "X-Apple-I-MD" in p,
              "| X-Apple-I-MD-M:", "X-Apple-I-MD-M" in p, flush=True)
    except Exception as e:
        print("[ani] SELFTEST FAILED:", repr(e), flush=True)
        # Print the real API so we can adapt if the method names differ.
        try:
            from anisette import Anisette
            print("[ani] Anisette attrs:", [n for n in dir(Anisette) if not n.startswith("_")], flush=True)
            print("[ani] instance attrs:", [n for n in dir(ANI) if not n.startswith("_")], flush=True)
        except Exception as e2:
            print("[ani] introspect failed:", e2, flush=True)
        sys.exit(1)
    print("[ani] listening on http://127.0.0.1:%d/" % port, flush=True)
    HTTPServer(("127.0.0.1", port), H).serve_forever()
