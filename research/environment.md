# Local development environment

Recorded 2026-12-08 from `sw_vers`, `system_profiler SPHardwareDataType`, `df -h /`.

| Item | Value |
|---|---|
| Machine | MacBook Pro (Mac14,9) |
| Chip | Apple M2 Pro, 10 cores (6P + 4E) |
| Memory | 16 GB unified |
| OS | macOS 26.5.1 (25F80) |
| Free disk | ~23 GB of 460 GB |
| Python | 3.14.3 |
| uv | 0.7.19 |
| Node | v22.21.1 |
| git | 2.46.0 |
| Homebrew | 7.0.6 |

## Implications for discovery (findings, not decisions)
- **Not the reference hardware.** §6.8 reference is a Mac mini M5 Pro, 24 GB. Any latency/memory figure measured here is indicative only and cannot stand in for G0.
- **16 GB < 24 GB budget** in §6.5 (generator ~5 GB + guard + classifiers + KV cache + OS ~6 GB). Running generator and guard together may not fit; the ~30B MoE class (needs 48 GB) cannot run here.
- **~23 GB free disk** limits how many 4-bit model weights can be held at once (~2.5–8 GB each). Ask before any download.
- Python 3.14 is very new; some ML packages may not ship wheels for it yet. Use `uv` with a pinned older Python per experiment if needed.
