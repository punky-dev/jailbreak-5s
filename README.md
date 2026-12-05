# jailbreak-5s

Notes and tooling for jailbreaking an iPhone 5s (A7, iOS 12.5.7) from a Fedora
Linux machine. Personal research project, for fun. Private repo.

Status as of 2026-12-05: **on hold** until a RAM upgrade. Every clean path is
currently either blocked by Apple or bottlenecked by memory. Findings below so
none of it has to be rediscovered.

## Device

- iPhone 5s, model `iPhone6,2`, A7 chip, iOS `12.5.7`
- UDID: `<your-device-UDID>` (get it with `idevice_id -l`)
- Detected over USB, pairing validated (trusted)

## Findings

### 1. Free Apple ID sideloading on Linux — currently broken (Apple-side)

Tool: `datspike/AltServer-Linux` v0.1.1 (a NyaMisty fork). Good choice: the
binary advertises **iOS 12.2+** support, so signing for iOS 12 is not the
problem.

The blocker is **anisette** (Apple device-attestation data). AltServer speaks
the old v1 protocol (plain `GET` → JSON with `X-Apple-I-MD` etc.). Every
server option was tried:

- `dadoum/anisette-v3-server:latest` (and monthly tags like `12-2026`) — this
  is v2.2.2, has no working v1 handler on `GET /`, returns `500`.
- `dadoum/anisette-server:latest` (the old v1 server) — **crashes**: the image
  is missing `libplist`.
- `Anisette.py` (Python, local provisioning) — reaches Apple and fails at the
  final provisioning step with:

  ```
  ec: -29003  "This action could not be completed due to possible environment mismatch"
  ```

`-29003` is an undocumented rejection **on Apple's side** during third-party
provisioning (a known open pyprovision issue, unresolved). This is the same
October-2026 breakage that made the maintained AltServer fork mark itself
"currently not functional". Conclusion: free Apple ID signing on Linux is dead
right now, through no fault of the setup.

### 2. checkra1n (checkm8, no Apple ID) — no A7 on Linux

`checkra1n` states, in every 0.12.x release: "A7 devices will currently not
work with the Linux version". On a Mac it works in ~5 minutes. No Mac here.

### 3. Plan

checkm8 touches Apple at all (no Apple ID, no anisette, no signing). So:

- **Simplest path:** any Mac + checkra1n. ~5 minutes.
- **This machine:** macOS in a VM (Docker-OSX or QEMU/KVM) + pass the iPhone
  through over USB in DFU mode + run checkra1n inside the VM. The hardware is
  fine (VT-x, KVM, disk), but there is **not enough RAM** (16 GB, already deep
  in swap; a macOS VM needs 6–8 GB). Do this after upgrading to 32 GB.

## Files

- `ani_v1_server.py` — small v1-anisette server on top of Anisette.py
  (`GET /` → JSON for AltServer). Hits `-29003` because of Apple, but the code
  works and will be useful if provisioning is reopened.
- `diag_prov.py` — diagnostic: runs provisioning and prints the real Apple
  responses (this is how `-29003` was caught).
- `setup.sh` — downloads the third-party binaries (AltServer, netmuxd, the
  Chimera IPA) that are intentionally kept out of the repo.

## How to continue (after RAM / on a Mac)

1. Bring up anisette (AltServer path) or skip it entirely (checkm8).
2. For the VM: Docker-OSX, pass the iPhone USB device through (the PID changes
   in DFU, so passing the whole host controller is more reliable), run
   checkra1n inside macOS.
3. checkra1n → Start → DFU → done. Semi-tethered: re-run from DFU after a
   reboot.
