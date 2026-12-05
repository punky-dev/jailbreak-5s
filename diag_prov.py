#!/usr/bin/env python3
# Diagnostic: run provisioning and print the REAL Apple responses instead of KeyError.
import anisette._session as S
from anisette import Anisette

captured = []
_orig = S.plistlib.loads
def tee(b, *a, **k):
    p = _orig(b, *a, **k)
    captured.append(p)
    return p
S.plistlib.loads = tee

print("[diag] init (download libs)...", flush=True)
ani = Anisette.init()
print("[diag] is_provisioned:", ani.is_provisioned, flush=True)
print("[diag] provisioning...", flush=True)
try:
    data = ani.get_data()
    print("[diag] SUCCESS. keys:", sorted(data), flush=True)
    print("[diag] X-Apple-I-MD len:", len(data.get("X-Apple-I-MD", "")), flush=True)
except Exception as e:
    print("[diag] FAILED:", repr(e), flush=True)
    print("[diag] number of plists parsed:", len(captured), flush=True)
    for i, p in enumerate(captured):
        print("---- plist", i, "----", flush=True)
        try:
            print(p, flush=True)
        except Exception as ee:
            print("  (unprintable:", ee, ")", flush=True)
