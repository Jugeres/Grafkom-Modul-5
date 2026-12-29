# Module 5 — AI Graphics: NeRF, World Models & AR (Candi Siwa / Stevia capture)

Course: *Grafika Komputer / Computer Graphics* (`25MP7716G030`), S1 Informatika semester 5.
This is the Module 5 starter repo extended with Afzal's Lab 1–3 work:
a **10-photo Stevia-bottle capture** + Samsung Galaxy A50 pinhole ray,
a **from-scratch NumPy differentiable renderer** (extended scene, gradient
verification, pitfall experiment), and an **AR web app of Candi Siwa
(Prambanan)** built from the student's own Module 3/4 OBJ.

**Rule preserved:** the pinhole ray generator, the volume-rendering compositing
formula, and the full differentiable-rendering training loop are **NumPy only**
(no PyTorch/JAX/autograd — the backward pass is hand-derived and checked
against finite differences in `tests.py`). The AR app (`ar_app/`) is a real,
deployable static web page (`<model-viewer>` + vanilla JS).

---

## Quick start

```powershell
# from repo root, using the project venv (Windows PowerShell)
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# Lab 1: capture manifest + by-hand pinhole ray on Samsung A50 photos
.venv\Scripts\python.exe lab1_pinhole.py

# Running examples (E1, E2)
.venv\Scripts\python.exe ray_generator.py
.venv\Scripts\python.exe volume_render.py

# Lab 2: deterministic capture -> train -> view-coverage diagnose & fix -> tests
.venv\Scripts\python.exe capture.py
.venv\Scripts\python.exe fit_nerf_toy.py
.venv\Scripts\python.exe nerf_bug.py
.venv\Scripts\python.exe tests.py
.venv\Scripts\python.exe break_gradient_demo.py
.venv\Scripts\python.exe experiment_pitfalls.py

# Lab 3: build the Candi Siwa GLB + hotspots, serve the AR app
cd ar_app
..\.venv\Scripts\python.exe make_siwa_glb.py
..\.venv\Scripts\python.exe -m http.server 8743
# open http://localhost:8743/index.html in a browser (serve over http, not file://)

# optional automated headless-browser verification
..\.venv\Scripts\python.exe -m pip install playwright
..\.venv\Scripts\python.exe -m playwright install chromium
..\.venv\Scripts\python.exe verify_ar_app.py    # -> ALL CHECKS PASSED (15 ok)
```

---

## Lab 1 — Capture & by-hand pinhole ray

- **Capture:** 10 photos of a 15 ml Stevia bottle, copied to
  `data/lab1_stevia_capture/stevia_01.jpeg` … `stevia_10.jpeg`
  (6 portrait 1200×1600, 4 landscape 1600×1200).
- **Documented limitation:** only 10 photos were used (module suggests 15–30);
  room lighting was backlit, the background is a plain white desk, and
  WhatsApp stripped **all EXIF metadata** (`exif_tags=0` on every file).
- **Phone (EXIF-verified):** the 11 original camera JPEGs are kept in
  `data/lab1_stevia_original/` (4032×3024, full EXIF): `samsung SM-A505F`,
  `FocalLength = 3.93 mm`, `FocalLengthIn35mmFilm = 26 mm` — this **confirms**
  the 26 mm-equivalent estimate previously inferred from the spec alone.
- **Pinhole estimate (`lab1_pinhole.py`):** on `stevia_02.jpeg` (1200×1600,
  diagonal 2000 px), `f_px = 26 / 43.2666 * 2000 = 1201.85 px`, principal point
  `(600, 800)`, chosen pixel `(800, 950)`:
  - unnormalised camera-space ray: `(0.1664, -0.1248, -1.0000)`
  - normalised ray: `(0.1629, -0.1222, -0.9790)` (unit length)
  - on a full-resolution original frame (4032×3024, diagonal 5040 px):
    `f_px = 3028.66 px` (same focal length, just not downscaled).
- Full manifest: `data/lab1_stevia_capture/capture_manifest.json`
  (includes the verified original EXIF block).

---

## Lab 2 — From-scratch renderer, gradient checks & pitfall experiment

### Original scene extension (`nerf_toy.py`)
Added `_SIDE_SHRINE_TIERS`: a small **three-tier side shrine (candi perwara /
stupa kecil)** with warm terracotta→gold colours, sitting on the corner of the
main candi's base terrace at `(x, z) = (0.78, 0.78)`, outside the tier-2
footprint and inside the base footprint. `capture.py` regenerated the 8-view
ring capture; `fit_nerf_toy.py` retrained the 12³ voxel grid:

| Metric | Result |
|---|---|
| Training MSE (iter 0 → 799) | `0.13648 → 0.00963` |
| Mean training-view PSNR | **20.43 dB** |
| Held-out novel view (22.5°) PSNR | **14.32 dB** |

### Gradient verification & "break it on purpose"
- `tests.py`: **ALL CHECKS PASSED (17 ok)**; analytic vs finite-difference
  gradient `max|err| = 4.89e-11` (threshold `1e-6`).
- `break_gradient_demo.py`: deliberately drops the suffix/background term
  from `backward_grid` — the same finite-difference check then fails loudly
  with `max|err| = 1.91e-01`. Confirms the test has teeth.

### Diagnose-and-fix: view coverage (`nerf_bug.py`, novel view 190°)
| Model | Mean training-view PSNR | Held-out novel-view PSNR |
|---|---|---|
| BUGGY — 2 views `[0, 20]` deg (20° baseline) | 20.81 dB (fits what it saw) | **9.34 dB** (floaters/collapse) |
| FIXED — 8 views spread 45° around full ring | 19.30 dB | **11.99 dB** |
| Improvement | | **+2.65 dB** |

Training-view PSNR alone would not reveal the bug: the 2-view grid actually
fits its own two photos slightly better (`20.81` vs `19.30` dB); only the
held-out novel view exposes the failure.

### Pitfall experiment 12.1 — crushed gradient from negative `sigma_raw` init
`experiment_pitfalls.py` trains the same 12³ grid (8 views, lr=100, 300 iters)
with different initial `sigma_raw` values; plot saved to
`out/pitfall_sigma_init.png`:

| Initial `sigma_raw` | Training MSE (iter 0 → final) |
|---|---|
| -5.0 (crushed: `sigmoid(-5) ≈ 0.0067`) | `0.10946 → 0.05917` |
| -2.0 | `0.06981 → 0.02055` |
| **0.0 (neutral, used by VoxelGrid)** | `0.13648 → 0.01697` |
| +2.0 | `0.15197 → 0.02485` |

Starting at `-5.0` visibly stalls convergence relative to the neutral `0.0`
start, confirming the pitfall numerically.

---

## Lab 3 — Pusaka3D: Candi Siwa Prambanan AR Explainer

- **Model:** `ar_app/assets/candi_siwa.glb` (49.3 KB, 594 triangles, 409 source
  vertices) converted from the student's own `mymodel (1).obj` — *Candi Siwa
  (Prambanan) low-poly blockout* (header: 1 unit = 30.92 m, real size 47 m tall
  × 34 m wide). Scaled to a **0.50 m tabletop miniature** (`ar-scale="fixed"`,
  `ar-placement="floor"`), preserving proportions: 0.50 m tall × 0.447 m wide.
- **Materials (flat-shaded, 4 height groups):** `kaki_candi`,
  `tubuh_candi`, `atap_bertingkat`, `ratna_puncak` (gold finial).
- **5 hotspots (`ar_app/assets/hotspots.json`, bilingual EN/ID):**
  1. `base` — Kaki Candi (Bhurloka)
  2. `penampil` — Tangga & Penampil
  3. `body` — Tubuh Candi / Garbhagriha (Bhuvarloka)
  4. `roof` — Atap Bertingkat (Svarloka)
  5. `stupa` — Ratna Puncak (crown finial, apex)
- **Provenance / licence:**
  `Asset provenance: ar_app/assets/candi_siwa.glb + hotspots.json — converted by ar_app/make_siwa_glb.py from mymodel (1).obj (Candi Siwa Prambanan low-poly blockout authored by Afzal for Module 3/4 coursework); no third-party/downloaded model or texture; educational text based on UNESCO World Heritage Centre, Prambanan Temple Compounds (whc.unesco.org/en/list/642/).`
- **Occlusion decision-with-prediction (Lab 3 poin 2):**
  - *Prediction before testing:* the `penampil` hotspot would be hardest to
    keep unoccluded, because it sits on a recessed front (+z) face beneath the
    overhanging tiered roof; rotating the camera away from the front/side
    should dim it first.
  - *Test (headless Chromium, default orbit `35deg 72deg 0.95m` vs rear
    `215deg` vs side `125deg`):* at default orbit **all 5 hotspots are fully
    visible** (opacity 1.0). At `215deg` the four face-mounted hotspots
    (`base`, `penampil`, `body`, `roof`) drop to opacity 0.25 while the
    upward-facing apex `stupa` stays at 1.0; at `125deg` only `body` (+x face)
    and `stupa` stay visible.
  - *Reconciliation:* the prediction was partly right — `penampil` is indeed
    dimmed from the rear/side — but at the default front view it is **not**
    occluded by the roof; the dominant factor is which way each hotspot's
    surface normal faces. Because hotspots are only placed on the +z/+x faces,
    rear views dim them all except the apex.
- **App fixes/changes:** updated `ar_app/index.html` (title, `candi_siwa.glb`,
  0.50 m camera orbit, provenance footer); fixed `ar_app/app.js` so the
  language toggle re-renders an open info panel immediately (starter only
  updated the quiz target) and updates hotspot `aria-label`s; updated
  `ar_app/verify_ar_app.py` (15 checks incl. occlusion + DOM Overlay layout).
- **Physical AR test — PASSED on Samsung Galaxy A50, Chrome 159.0.8154.112
  (Android, 2026-12-29):** tapped *View in your space (AR)* on the GitHub Pages
  URL; WebXR AR session launched and the 0.50 m Candi Siwa miniature appeared
  sitting on the desk in front of the laptop, all 5 hotspot `+` markers pinned
  to the model. Evidence: `docs/evidence/ar_samsung_a50_webxr_tableside.jpg`
  (AR camera view) and `docs/evidence/ar_samsung_a50_3d_hotspots.jpg` (3D view).
- **Bug found on-device & fixed (AR DOM Overlay):** in the WebXR session the
  hotspot `+` buttons were tappable, but tapping them showed **no info panel**.
  Root cause: `#info-panel` and `#quiz-banner` were siblings *outside*
  `<model-viewer>`; during WebXR AR the element acts as the DOM Overlay root,
  so only its own descendants (hotspots are slotted children) stay visible on
  top of the camera feed. Fix: moved both elements inside `<model-viewer>`
  (default slot) and set `pointer-events: auto; z-index: 10` on them; added a
  regression check to `verify_ar_app.py`.
- **Automated verification:** `python verify_ar_app.py` → **ALL CHECKS PASSED
  (15 ok)** locally and against the live GitHub Pages URL. Screenshots in
  `ar_app/screenshots/`: `m5_ar_overview.png`, `m5_ar_infopanel_en.png`,
  `m5_ar_infopanel_id.png`, `m5_ar_quizmode.png`.
- **Hosted URL (GitHub Pages, HTTPS):**
  `https://jugeres.github.io/Grafkom-Modul-5/` (redirects to `ar_app/`;
  direct link `https://jugeres.github.io/Grafkom-Modul-5/ar_app/`).

> Legacy starter files `ar_app/make_temple_glb.py` and
> `ar_app/assets/pusaka_temple.glb` are kept for reference but are **not**
> used by the current app.

---

## Unit table

| File | Job |
|---|---|
| `lab1_pinhole.py` | Lab 1 capture manifest, EXIF-verified Samsung A50 focal length and pinhole ray |
| `ray_generator.py` | pinhole camera: pixel → camera-space ray direction; batched `generate_rays()` |
| `volume_render.py` | density → alpha, front-to-back compositing along a ray |
| `nerf_toy.py` | analytic scene (**+ Lab 2 three-tier side shrine**), look-at camera, learnable `VoxelGrid`, hand-derived `backward_grid()`, training loop |
| `capture.py` | deterministic 8-view ring capture (PPM + `poses.json`) |
| `fit_nerf_toy.py` | trains the grid; reports train/novel-view PSNR; writes comparison PPMs |
| `nerf_bug.py` | diagnose-and-fix: 2 clustered views vs 8 spread views |
| `break_gradient_demo.py` | "break it on purpose": drops suffix term, shows finite-difference fail |
| `experiment_pitfalls.py` | §12.1 crushed-gradient plot for `sigma_raw` init values |
| `tests.py` | E1–E2 + analytic-vs-finite-difference gradient check + view-coverage regression |
| `ar_app/make_siwa_glb.py` | builds `candi_siwa.glb` (0.50 m, 4 materials) + bilingual `hotspots.json` from `mymodel (1).obj` |
| `ar_app/index.html`, `app.js`, `style.css` | Pusaka3D Candi Siwa AR Explainer (`<model-viewer>` + hotspots + quiz + EN/ID) |
| `ar_app/verify_ar_app.py` | headless Chromium (Playwright) end-to-end check incl. occlusion + AR DOM Overlay layout |
| `docs/evidence/` | physical-device evidence: Samsung A50 3D view + WebXR AR screenshot |

---

## Known deviations / notes

1. **No real phone capture / nerfstudio / COLMAP / GPU training on this host.**
   Lab 1 uses 10 WhatsApp photos of a Stevia bottle (backlit, EXIF stripped);
   Lab 2's reconstruction is the deterministic NumPy voxel-grid stand-in
   (nearest-voxel lookup, not trilinear) on a synthetic 8-view ring of the
   analytic candi+side-shrine scene. `nerfstudio`/`Instant-NGP` are the real
   tools described in §10 of the module PDF, not run here.
2. **Lab 1 photo limitation:** only 10 compact photos were used in
   `data/lab1_stevia_capture/` because of backlight; mixed portrait/landscape
   orientations (6 portrait, 4 landscape); plain white desk background. The
   11 full-resolution originals with intact EXIF are archived in
   `data/lab1_stevia_original/` and verify the 26 mm equivalent.
3. **Lab 3 asset:** procedurally converted from the student's own low-poly OBJ
   (`mymodel (1).obj`); flat-shaded; 0.50 m tabletop miniature. No external
   marketplace/AI asset; educational content cites UNESCO World Heritage
   Centre's Prambanan Temple Compounds page.
4. **On-device finding:** the first physical test (Samsung A50, Chrome
   159.0.8154.112) exposed that info panels placed outside `<model-viewer>`
   are hidden during WebXR AR; fixed by moving them inside the viewer (see
   Lab 3 above). `verify_ar_app.py` still only verifies up to the AR launch
   (headless Chromium cannot enter WebXR), so the on-device check remains the
   evidence for the AR overlay fix.

---

## Verified

**Verified (2026-12-29, Windows + Python 3.12.3 + NumPy 2.6.0):** fresh clone of `https://github.com/Jugeres/Grafkom-Modul-5` (commit `0ca715f`) → `pip install -r requirements.txt` → `python lab1_pinhole.py` → `python ar_app/make_siwa_glb.py` → `python tests.py` **ALL CHECKS PASSED (17 ok)** → `python -m http.server 8743` serves the app (`HTTP 200`); `verify_ar_app.py` **15/15** locally and on the live GitHub Pages URL; physical WebXR AR **PASSED on a Samsung Galaxy A50 (`SM-A505F`), Chrome 159.0.8154.112**, including hotspot info panel in AR (`docs/evidence/ar_samsung_a50_webxr_infopanel.jpg`).

| Item | Status | Date | Toolchain |
|---|---|---|---|
| `lab1_pinhole.py` | run green: 10 WhatsApp photos + 11 originals EXIF (`SM-A505F`, `3.93 mm` / `26 mm eq` confirmed); f_px=1201.85 (orig 3028.66), ray `(0.1629, -0.1222, -0.9790)` | 2026-12-29 | Python 3.12.3, Pillow, venv |
| `capture.py` / `fit_nerf_toy.py` (side-shrine scene) | run green: train 20.43 dB, novel 14.32 dB, MSE `0.13648 → 0.00963` | 2026-12-29 | NumPy 2.6.0 |
| `tests.py` | **ALL CHECKS PASSED (17 ok)**; gradient `4.89e-11`; coverage gap `+2.65 dB` | 2026-12-29 | same |
| `break_gradient_demo.py` | fails as intended: `max|err| = 1.91e-01` (threshold `1e-6`) | 2026-12-29 | same |
| `nerf_bug.py` | buggy novel 9.34 dB vs fixed 11.99 dB (`+2.65 dB`) | 2026-12-29 | same |
| `experiment_pitfalls.py` | run green; final MSE: `-5.0 → 0.05917`, `0.0 → 0.01697`; plot in `out/` | 2026-12-29 | NumPy 2.6.0, matplotlib 3.11.2 |
| `ar_app/make_siwa_glb.py` | run green: `candi_siwa.glb` 49.3 KB, 594 tris, 4 materials; 5 hotspots; 0.50 m tall | 2026-12-29 | pygltflib 1.16.5 |
| `ar_app/verify_ar_app.py` | **ALL CHECKS PASSED (15 ok)** in headless Chromium (local + live GitHub Pages); occlusion + DOM Overlay checks included | 2026-12-29 | Playwright 1.66.1 |
| GitHub Pages deploy | `https://jugeres.github.io/Grafkom-Modul-5/ar_app/` live (`200 OK`), pages build `success` | 2026-12-29 | GitHub Pages, `.nojekyll` |
| Real device AR session | **PASSED (re-tested after redeploy)** — Samsung Galaxy A50 (`SM-A505F`), Chrome 159.0.8154.112, WebXR AR on GitHub Pages: 0.50 m Candi Siwa placed on desk, 5 hotspots pinned, tapping a hotspot now shows the info panel inside AR. Evidence: `docs/evidence/ar_samsung_a50_webxr_infopanel.jpg` (info panel inside AR), `ar_samsung_a50_webxr_tableside.jpg` (AR camera view), `ar_samsung_a50_3d_hotspots.jpg` (3D view). Bug "hotspot tap shows no info" found on-device, fixed by moving panels inside `<model-viewer>` (DOM Overlay) | 2026-12-29 | Android + Chrome |
