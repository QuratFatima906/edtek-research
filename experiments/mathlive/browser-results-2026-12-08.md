# Browser run: 2026-12-08

- **Setup:** Chromium via Playwright, `http://127.0.0.1:8765`, mathlive 0.111.4, compute-engine 0.214.0.
- **Method:** each input was typed with `pressSequentially` (one key at a time, as a child on a physical keyboard would), then read back with `mf.getValue()` and `ce.parse(latex, {form:'raw'})`.

| Keys typed | MathLive LaTeX | Raw MathJSON | Meaning | Child likely meant |
|---|---|---|---|---|
| `1/2+1/3` | `\frac{1}{2+\frac13}` | `["Divide",1,["Add",2,["Divide",1,3]]]` | 1 ÷ (2 + 1/3) = **3/7** | 1/2 + 1/3 = 5/6 ❌ |
| `1/2` `→` `+1/3` | `\frac12+\frac13` | `["Add",["Divide",1,2],["Divide",1,3]]` | 5/6. SymPy returned `\frac{5}{6}` (screenshot) | ✅ |
| `1 1/2` | `\frac{11}{2}` | `["Divide",11,2]` | **11/2**. The space is dropped | 1½ = 3/2 ❌ |
| `3x+5=20` | `3x+5=20` | `["Equal",["Add",["InvisibleOperator",3,"x"],5],20]` | equation | ✅ |
| `12:18` | `12:18` | `["Colon",12,18]` | ratio, kept structurally (not evaluated) | ✅ structure; ratio meaning is ours |

**Page weight** (Resource Timing, server sends uncompressed): 49 requests, about 6.9 MB.

| Item | Size | Files |
|---|---|---|
| Compute Engine | 5,866 KB | 26 |
| `mathlive.min.mjs` | 827 KB | 1 |
| Fonts | 254 KB | 20 |

Gzip estimates from local `gzip -9`: Compute Engine about 2.8 MB if every chunk loads, `mathlive.min.mjs` about 223 KB.
