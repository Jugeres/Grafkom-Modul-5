# Module 5 — AI Graphics: NeRF, World Models & AR

**Final Report — Lab Activities 1–3 and Analysis Assignment A1–A5**

- **Author:** Raza Afzal (Afzal)
- **Programme:** S1 Informatika, Semester 5 — Fakultas Teknik, Universitas Muhammadiyah Surabaya
- **Course:** Grafika Komputer / Computer Graphics (25MP7716G030)
- **Date:** 29 December 2026
- **Repository:** https://github.com/Jugeres/Grafkom-Modul-5
- **Live AR app:** https://jugeres.github.io/Grafkom-Modul-5/ar_app/

---

## 1. Capture and by-hand pinhole ray (A1)


### 1.1 The capture: 10 Stevia photos, plus 11 EXIF-verified originals


For Lab 1 I photographed my own subject — a 15 ml **Stevia** bottle — in a backlit room on a plain white desk using a **Samsung Galaxy A50 (`SM-A505F`)**. The working capture set is 10 photos archived as `data/lab1_stevia_capture/stevia_01.jpeg` … `stevia_10.jpeg` (6 portrait at 1200×1600 px and 4 landscape at 1600×1200 px). Because the files were forwarded through WhatsApp, every file arrived **resized and with all EXIF metadata stripped** (`exif_tags = 0` on all 10 files). To keep the camera calibration verifiable rather than guessed, the 11 original 4032×3024 camera JPEGs are archived alongside in `data/lab1_stevia_original/`; all 11 carry intact EXIF: `Make = samsung`, `Model = SM-A505F`, `FocalLength = 3.93 mm`, `FocalLengthIn35mmFilm = 26 mm`, with orientation tags 3, 6 or 8.


**Table 1. Lab 1 capture at a glance.**

| Property | Working capture (`lab1_stevia_capture/`) | Originals (`lab1_stevia_original/`) |
| --- | --- | --- |
| Files | 10 JPEGs: `stevia_01.jpeg` … `stevia_10.jpeg` | 11 JPEGs: `20261229_1046xx.jpg` … |
| Resolution | 1200×1600 (6 portrait), 1600×1200 (4 landscape) | 4032×3024 (all), portrait via EXIF orientation |
| EXIF | stripped by WhatsApp (`exif_tags = 0` on every file) | full EXIF; all agree on model and focal length |
| Device / optics | inferred from originals | Samsung SM-A505F; 3.93 mm native, 26 mm full-frame equivalent |
| Use in this report | by-hand pinhole ray on `stevia_02.jpeg` | verifies the device and the 26 mm equivalent focal length |


**Documented limitations.** The module recommends 15–30 photos spread over as much of the full angle range as possible. Only 10 usable photos were kept: the room was backlit, the subject is a single small label bottle with little texture, and the plain white desk gives few features to match. Portrait and landscape frames are mixed. The full-resolution originals are therefore kept mainly as calibration evidence; Lab 2’s reconstruction uses the deterministic analytic scene described in Section 2 (a documented deviation from a real phone capture) rather than pretending these 10 compressed photos with no camera poses are a complete NeRF capture.


![Figure 1. The chosen pixel (u, v) = (800, 950) on stevia_02.jpeg (1200×1600), on the right side of the Stevia bottle label. The annotated crosshair marks the pixel whose camera-space ray is derived by hand in Section 1.2.](report_figures/fig1_stevia_ray.png)

*Figure 1. The chosen pixel (u, v) = (800, 950) on `stevia_02.jpeg` (1200×1600), on the right side of the Stevia bottle label. The annotated crosshair marks the pixel whose camera-space ray is derived by hand in Section 1.2.*


### 1.2 Pinhole ray by hand and confirmation with ray_generator.py


The camera model is Module 3’s pinhole camera run backwards. Camera space looks down −z with +x right and +y up; image v grows downward, so the vertical term carries a minus sign. For a pixel (u, v), focal lengths fx = fy = f in pixels, principal point (cx, cy), the unnormalised camera-space direction is `d = ((u − cx)/f, −(v − cy)/f, −1)`. Because WhatsApp removed the calibration data, I use the standard assumptions of a centred principal point (cx = w/2, cy = h/2) and square pixels, with f derived from the EXIF 26 mm full-frame-equivalent focal length and the image diagonal. On a 35 mm full-frame sensor the diagonal is √(36² + 24²) = 43.2666 mm, so f_px = (26 / 43.2666) × diagonal_px.


**Table 2. By-hand pinhole ray computation for pixel (800, 950) of `stevia_02.jpeg`.**

| Step | Expression | Result |
| --- | --- | --- |
| Image and diagonal | 1200×1600; √(1200² + 1600²) | 2000.0 px |
| Focal length in pixels | f = (26 / 43.2666) × 2000 | 1201.85 px (fx = fy) |
| Principal point | (w/2, h/2) | (600.0, 800.0) px |
| Chosen pixel | right side of the bottle label | (u, v) = (800, 950) |
| x component | (800 − 600) / 1201.85 | +0.16641 |
| y component | −(950 − 800) / 1201.85 | −0.12481 |
| z component | camera looks down −z | −1.00000 |
| Unnormalised ray `d` | (x, y, z) | (0.1664, −0.1248, −1.0000) |
| Length ‖d‖ | √(0.16641² + 0.12481² + 1²) | 1.02141 |
| Normalised ray `d/‖d‖` | (0.16641, −0.12481, −1) / 1.02141 | **(0.1629, −0.1222, −0.9790)** |
| Full-resolution cross-check | 4032×3024 → diagonal 5040 px; f = (26 / 43.2666) × 5040 | f_px = 3028.66 px (same direction) |


To the required at least three decimals the ray is **(0.163, −0.122, −0.979)**. `lab1_pinhole.py` performs the same arithmetic and calls `ray_generator.pixel_to_camera_dir(u, v, f_px, f_px, cx, cy)` directly; the function returns the identical vector. The relevant command output is:


**Listing 1. Confirmation with ray_generator.py (run from a clean clone; full transcript in Appendix A).**

```text
$ .venv\Scripts\python.exe lab1_pinhole.py
  ...
  device = SM-A505F, native FocalLength = 3.93 mm, FocalLengthIn35mmFilm = 26 mm
  image = stevia_02.jpeg (1200x1600), diagonal = 2000.0 px
  f_px = 1201.85 px, principal point = (600.0, 800.0)
  original frame 4032x3024: diagonal = 5040.0 px, f_px = 3028.66 px
  pixel (u,v) = (800, 950)
  unnormalised camera-space direction = (0.1664, -0.1248, -1.0000)
  normalised direction                = (0.1629, -0.1222, -0.9790)
  ||normalised|| = 1.000000
```


The matching is exact to floating-point precision; the manifest `data/lab1_stevia_capture/capture_manifest.json` records the pixel, both vectors, the principal point and the EXIF verification block. Two implementation details are worth keeping straight in the viva: `pixel_to_camera_dir()` uses the exact pixel coordinates given to it, while the batched `generate_rays(width, height, …)` samples pixel centres (u + 0.5, v + 0.5) on a regular grid and normalises each direction; and `camera_to_world_ray()` then rotates the camera-space direction by the camera-to-world rotation and pairs it with the camera position as origin.


### 1.3 Reading nerfstudio: how its camera representation differs from ray_generator.py


`ray_generator.py` implements a deliberately minimal **ideal pinhole** camera. One focal length (or fx/fy) and one principal point are shared by every pixel; lens distortion is absent; each image is described by a single rigid camera-to-world transform and a camera position. Every ray through pixel (u, v) is a straight line from the same origin with direction ((u − cx)/fx, −(v − cy)/fy, −1), rotated into world space and normalised. This is exactly the projection model of Module 3, inverted, and it is all the toy renderer needs because the analytic scene is rendered with the same pinhole it is reconstructed with.


nerfstudio represents cameras much more generally. Its “Camera Models” documentation shows three camera types — **perspective, fisheye and equirectangular** — each producing a different pattern of rays across the image. Even its perspective camera is not just a pinhole: it supports a **per-camera distortion model with six parameters**, `[k1, k2, k3, k4]` for radial distortion and `[p1, p2]` for tangential distortion, applied per pixel before the pinhole projection. Each image also carries its own intrinsics, distortion coefficients and camera-to-world pose (usually estimated by COLMAP/SfM and stored alongside the images). nerfstudio’s **Nerfacto** method goes further: it explicitly lists **camera pose refinement**, per-image appearance conditioning, proposal sampling, scene contraction and hash encoding as its components. The pose-refinement documentation notes that poses from phones (for example Record3D captures) are often imperfect, and that misaligned poses produce cloudy artifacts and a loss of sharpness and detail — so the camera itself is optimised jointly with the scene.


A real phone camera needs this richer model for two reasons. First, a 26 mm-equivalent phone lens is a short, wide-angle lens: straight lines near the image border bend measurably, which radial distortion `k1…k4` (and decentering, `p1, p2`) can model but a pinhole cannot. A pinhole fit to uncorrected pixels assigns systematically wrong ray directions, largest at the edges where multi-view overlap is most informative, and those errors turn into blur, ghosting and pose drift during reconstruction. Second, phone captures are hand-held and come from an auto-exposed, auto-focusing device whose poses and per-image brightness vary; pose refinement and appearance conditioning absorb the residual pose error and exposure changes instead of forcing the scene to explain them. Fisheye/equirectangular models cover capture modes where no single pinhole is valid at all. My Lab 1 calculation is therefore a first-order estimate valid under the ideal-pinhole assumption; it is the right hand-check for one pixel, but a production reconstruction would calibrate and distort-correct the camera as nerfstudio does.


### 1.4 Accuracy has stakes: provenance and consent after ArtStation (2022) and Nefertiti (2016)


Two incidents show that provenance and consent are part of the graphics pipeline, not paperwork added afterwards.


**ArtStation, December 2022.** In mid-December 2022, users of the Epic-owned portfolio site ArtStation protested AI-generated images appearing on its trending page by filling it with an anti-AI logo designed by illustrator Alexander Nanitchkov. On **17 December 2022**, PC Gamer (Ted Litchfield) reported that ArtStation would let users tag individual works with a “NoAI” HTML tag, or enable the setting across an entire portfolio, and had updated its terms of service to prohibit automated platforms from using tagged art. The report also noted that enforcement was unclear and many artists’ concerns remained — the tag was opt-in, not default. **(a) What changed:** artists began treating an explicit consent/opt-out mark (NoAI) as a normal part of publishing work, and the platform’s terms formally recognised that boundary between human-made and AI-training use, even if detection and enforcement are still contested.


**Nefertiti, 2016.** In February 2016 the artists Nora Al-Badri and Jan Nikolai Nelles claimed to have covertly scanned the bust of Nefertiti at Berlin’s Neues Museum and released a 3D model as *The Other Nefertiti*. On **9 March 2016** the Staatliche Museen zu Berlin published “Response to the Alleged ‘Nefertiti Hack’ at the Neues Museum”, stating that the museum had not received any request to use the existing 2008 Trigon Art scan, that it was investigating how the artists produced their model, and that while visitors may generally photograph or scan exhibits without disruptive equipment, any commercial use requires written approval. On the same day Hyperallergic (Claire Voon, “Could the Nefertiti Scan Be a Hoax — and Does that Matter?”) reported that questions had been raised about whether the released scan was authentic at all. **(a) What changed:** museums and the cultural-heritage community now treat scan data as an asset with a chain of custody — who scanned it, under what permission, and under which licence — and an unauthorised release is treated as an ethical and legal problem rather than neutral “open” data.


**(b) The exact provenance line in my README.md** for the Lab 3 assets is:


> Asset provenance: ar_app/assets/candi_siwa.glb + hotspots.json — converted by ar_app/make_siwa_glb.py from mymodel (1).obj (Candi Siwa Prambanan low-poly blockout authored by Afzal for Module 3/4 coursework); no third-party/downloaded model or texture; educational text based on UNESCO World Heritage Centre, Prambanan Temple Compounds (whc.unesco.org/en/list/642/).


An equivalent provenance record is stored inside `ar_app/assets/hotspots.json` (its `provenance` and `sources` fields) and stated in the app’s page footer, so the provenance travels with the asset rather than living only in one document.


**(c) One automated check that could catch a missing provenance line before it ships.** A CI lint is the most reliable place: a GitHub Actions workflow (`.github/workflows/provenance.yml`) runs a small `scripts/check_provenance.py` on every push and pull request. The script fails with a non-zero exit code unless (i) `README.md` contains a non-empty line beginning `Asset provenance:`, (ii) every file under `ar_app/assets/` (model, `hotspots.json`, textures) is listed in a required `assets_provenance.json` manifest with non-empty `author`, `license`, `source_url` and `conversion_script` fields, and (iii) no unlisted asset is referenced by `ar_app/index.html`. Because GitHub Pages deploys from the same repository, a red lint blocks the broken state before it can go live. This directly targets §12.6 of the brief (“shipping an AI-generated or scanned asset with no licence record”): the build cannot pass while any shipped asset lacks a recorded origin.


## 2. From-scratch renderer, gradient verification and own scene extension (A2)


### 2.1 NumPy-only implementation and Examples E1–E2


The ray generator (`ray_generator.py`), volume-rendering compositing (`volume_render.py`) and the toy differentiable renderer with its hand-derived backward pass (`nerf_toy.py`) use **NumPy and the Python standard library only** — no PyTorch, JAX or autograd anywhere. `tests.py` reproduces Examples E1 and E2 exactly; the numbers, not merely “passed”, are shown below.


**Table 3. Examples E1–E2 reproduced by tests.py (clean-clone run).**

| Example | Quantity | Expected | tests.py output (key numbers) |
| --- | --- | --- | --- |
| E1 | Camera-space ray for pixel (400, 240), f = 100 px, principal point (320, 240) | (0.8, 0, −1) | `[ok] (0.8): got=0.8`; `(0.0): got=-0.0`; `(-1.0): got=-1.0` |
| E1 | Normalised ray | (0.625, 0, −0.781) | got `0.6246950475544243`, `-0.0`, `-0.7808688094430303`; length `0.9999999999999999` |
| E2 | Compositing weights, three samples (α = 0.5, 0.5, 1) | (0.5, 0.25, 0.25), background 0.0 | weights `0.5`, `0.25`, `0.25`; background weight `0.0`; weights + background = `1.0` |
| E2 | Final pixel colour (red, green, blue samples) | (0.5, 0.25, 0.25) | `(0.5, 0.25, 0.25)` — each channel checked |


The arithmetic is short enough to check by eye. For E1, x = (400 − 320)/100 = 0.8, y = −(240 − 240)/100 = 0 and z = −1, so the unnormalised ray is (0.8, 0, −1). Its norm is √(0.8² + 0² + 1²) = √1.64 = 1.2806, giving the normalised ray (0.625, 0, −0.781). For E2, the first sample has transmittance T₁ = 1 and α₁ = 0.5, so w₁ = 0.5 and the remaining transmittance is 0.5. The second sample has T₂ = 0.5, α₂ = 0.5, so w₂ = 0.25 and T₃ = 0.25. The third sample is a hard opaque surface (α₃ = 1), so w₃ = 0.25 and the transmittance after it is 0. The three weights plus zero background weight sum to 1, and the final colour is 0.5·red + 0.25·green + 0.25·blue = (0.5, 0.25, 0.25).


### 2.2 Finite-difference gradient check and “break it on purpose”


`nerf_toy.backward_grid()` is derived by hand: for each sample k, the derivative of the rendered colour with respect to α_k is its own contribution minus the rescaled sum of everything behind it, because raising α_k also blocks more of the light that comes later. The implementation builds that “everything behind me” term with one reverse cumulative sum, then chains through α = 1 − e^{−σδ}, the softplus activation for density and the sigmoid activation for colour. Since no autograd library is involved, the independent check is numerical: `tests.py` creates a seeded 4³ `VoxelGrid` with random raw density and colour values, renders a 4×3 image (8 samples per ray) at an arbitrary camera, and compares the analytic gradients for six random voxels (density plus all three colour channels) with central finite differences of the actual forward renderer at ε = 1×10⁻⁴.


Then `break_gradient_demo.py` runs the same comparison against a deliberately broken backward pass that drops the suffix/background term — pretending that raising a sample’s opacity does not block anything behind it. The results are:


**Table 4. Gradient verification: the real check and the deliberately broken backward pass.**

| Check | Backward pass used | Worst mismatch max\|err\| | Threshold | Outcome |
| --- | --- | --- | --- | --- |
| test_backward_matches_finite_difference | Full `backward_grid` (suffix term included) | **4.89 × 10⁻¹¹** | < 1 × 10⁻⁶ | Pass — 7 orders of magnitude below threshold |
| break_gradient_demo.py | `backward_grid` with suffix + background term dropped | **1.91 × 10⁻¹** | < 1 × 10⁻⁶ | Fails loudly, as intended (~5 orders above threshold) |


Why this proves the test has teeth: the finite-difference side never reads the analytic formula — it only calls the forward renderer, nudges one parameter and measures how the loss changes. If the backward pass omits a real contribution (here, the occlusion of everything behind sample k), the numerical and analytic derivatives disagree by an amount proportional to that omitted term. Dropping the suffix term moves the worst error from 4.89 × 10⁻¹¹ to 1.91 × 10⁻¹, so the same check that passes the correct code rejects the broken code decisively; a green run is therefore evidence about the formula, not a tautology.


### 2.3 Own scene extension and 8-view reconstruction


I extended `nerf_toy.scene_density_color` with an original shape: `_SIDE_SHRINE_TIERS`, a **three-tier side shrine** (a small *candi perwara* / stupa kecil) in a warm terracotta-to-gold palette. It stands on the corner of the main candi’s base terrace at (x, z) = (0.78, 0.78), outside the tier-2 footprint but inside the base footprint, so it reads as a separate small structure beside the temple rather than as part of its roof. `capture.py` regenerated the committed deterministic 8-view ring capture of the extended scene: 20×16 px, 50° field of view, 32 samples per ray, near/far = 1/5, camera radius 3.0 and height 1.0, at angles 0°, 45°, …, 315° (PPM images plus `poses.json` in `data/pusaka_capture/`).


`fit_nerf_toy.py` then trains a 12³ `VoxelGrid` (12³ × 4 = 6,912 learnable raw values: one density and three colour channels per voxel) for 800 iterations at learning rate 100, and evaluates a genuinely held-out view at 22.5° — exactly between the 0° and 45° training views.


**Table 5. Lab 2 reconstruction of the extended scene (main candi + three-tier side shrine).**

| Metric | Result |
| --- | --- |
| Training MSE, iteration 0 → 799 | 0.13648 → 0.00963 |
| Mean training-view PSNR | **20.43 dB** |
| Held-out novel view (22.5°) PSNR | **14.32 dB** |


![Figure 2. Lab 2 held-out novel view at 22.5° with the added side shrine: analytic target, predicted image from the trained 12³ voxel grid, and absolute difference amplified 4×. The predicted image recovers the stepped temple mass and the small corner shrine; the residual is concentrated at silhouette edges and fine tiers.](report_figures/fig2_novel_view.png)

*Figure 2. Lab 2 held-out novel view at 22.5° with the added side shrine: analytic target, predicted image from the trained 12³ voxel grid, and absolute difference amplified 4×. The predicted image recovers the stepped temple mass and the small corner shrine; the residual is concentrated at silhouette edges and fine tiers.*


The side shrine is visible in the novel-view prediction (the small warm-coloured block beside the main silhouette), confirming that the added shape is actually represented by the captured views and reconstructed rather than ignored. The gap between 20.43 dB on training views and 14.32 dB on the unseen view reflects the deliberately tiny setup: a 12³ nearest-voxel grid (no trilinear interpolation), no positional encoding or neural network, fixed grey-ish colour smoothness, and only eight views. The held-out angle is an interpolation test (between two training views), so 14.32 dB is a reasonable demonstration of the mechanism rather than a competitive NeRF result.


## 3. Diagnose and fix, with evidence (A3)


### 3.1 The bug: too few, too-similar training views (`nerf_bug.py`)


`nerf_bug.py` holds architecture, seed, learning rate, iteration count and evaluation view fixed, and varies only the training views. **BUGGY** trains on 2 views at 0° and 20° (a 20° baseline — almost the same viewpoint). **FIXED** trains on 8 views every 45° around the full ring (0°, 45°, …, 315°). Both use the 12³ voxel grid, learning rate 100 and 500 iterations, and both are evaluated on the same held-out novel view at **190°**, far from the buggy pair’s narrow cluster.


**Table 6. Diagnose-and-fix results on the held-out 190° novel view.**

| Model | Training views | Mean training-view PSNR | Held-out novel-view PSNR (190°) |
| --- | --- | --- | --- |
| BUGGY | 2 views: 0°, 20° (20° baseline) | 20.81 dB — fits what it saw | **9.34 dB** — floaters / collapse |
| FIXED | 8 views: 45° ring | 19.30 dB | **11.99 dB** |
| Improvement |  |  | **+2.65 dB** (threshold for the test: > 1.0 dB) |


**Would I have suspected a problem from the training curve and training-view PSNR alone? No.** That is the point of the exercise. The buggy 2-view model’s mean training-view PSNR is **20.81 dB — actually higher than the fixed model’s 19.30 dB** — and its training MSE falls to a low value. Those numbers only say that the optimiser fit the two images it was given. With only two views 20° apart, the reconstruction problem is severely underconstrained: many different 3D density fields reproduce those two images almost exactly while placing density where nothing was observed, which is what “floaters” means here. Training-view PSNR measures optimisation on seen data; it contains no evidence about novel views. The 2-view grid has effectively memorised its two photographs, and it pays for that on the unseen side of the object.


### 3.2 Proof that spreading the views fixes it


When the training set is spread around the full ring, the held-out 190° novel-view PSNR rises from **9.34 dB to 11.99 dB — an improvement of +2.65 dB**, comfortably above the > 1 dB threshold required by the brief. `tests.py` encodes this as a regression test (`8-view vs 2-view novel-view PSNR gap = 2.65 dB (want > 1.0 dB)`). Notice the trade-off: the fixed model’s mean training-view PSNR is lower (19.30 vs 20.81 dB) because one coarse 12³ grid must now compromise across eight views instead of overfitting two. Lower training fit with a +2.65 dB better novel view is exactly the behaviour we want — the fix improves generalisation, not training-set score.


![Figure 3. Held-out 190° novel view: analytic target, buggy 2-view reconstruction (0° and 20°, 9.34 dB) showing the collapsed/floaters result, and fixed 8-view full-ring reconstruction (11.99 dB). Spreading the views out recovers the temple and side-shrine structure from an angle no training photo ever saw.](report_figures/fig3_view_coverage.png)

*Figure 3. Held-out 190° novel view: analytic target, buggy 2-view reconstruction (0° and 20°, 9.34 dB) showing the collapsed/floaters result, and fixed 8-view full-ring reconstruction (11.99 dB). Spreading the views out recovers the temple and side-shrine structure from an angle no training photo ever saw.*


### 3.3 Improvement driven by a pitfall (§12.1): crushed gradient from too-negative σ_raw initialisation


Of the offered improvements I chose §12.1, the crushed-gradient pitfall. Density is reparameterised as σ = softplus(σ_raw) = ln(1 + e^{σ_raw}), so dσ/dσ_raw = sigmoid(σ_raw). Initialising the learnable density at σ_raw = −5 looks like a reasonable “mostly empty” guess, but softplus(−5) ≈ 0.0067 and the gradient multiplier sigmoid(−5) ≈ 0.0067 is about 150× smaller than at σ_raw = 0 (sigmoid(0) = 0.5). Every density update is crushed from step 0, so training visibly stalls even though the gradient is not literally zero. `experiment_pitfalls.py` trains the same 12³ grid on the 8-view ring (learning rate 100, 300 iterations, same seed) from four initial values of σ_raw:


**Table 7. §12.1 pitfall experiment: initial σ_raw versus convergence (8 views, lr = 100, 300 iterations).**

| Initial σ_raw | softplus(σ_raw) at start | Gradient factor sigmoid(σ_raw) | Training MSE, iter 0 → final |
| --- | --- | --- | --- |
| −5.0 (crushed) | 0.0067 | 0.0067 | 0.10946 → **0.05917** (stalls) |
| −2.0 | 0.1269 | 0.1192 | 0.06981 → 0.02055 |
| **0.0 (neutral — VoxelGrid default)** | 0.6931 (= ln 2) | 0.5000 | 0.13648 → **0.01697** (best final) |
| +2.0 | 2.1269 | 0.8808 | 0.15197 → 0.02485 |


![Figure 4. Training MSE versus iteration for initial σ_raw ∈ {−5, −2, 0, +2}. The −5.0 curve (crushed gradient) remains far above the neutral 0.0 curve; initialising at an extreme hurts convergence.](report_figures/fig4_pitfall_sigma_init.png)

*Figure 4. Training MSE versus iteration for initial σ_raw ∈ {−5, −2, 0, +2}. The −5.0 curve (crushed gradient) remains far above the neutral 0.0 curve; initialising at an extreme hurts convergence.*


The experiment confirms §12.1 numerically: starting at σ_raw = −5.0 ends at MSE **0.05917**, about **3.5× worse** than the neutral 0.0 start’s **0.01697**, and visibly flattens over the 300 iterations; −2.0 and +2.0 also finish worse than 0.0. The actionable improvement is therefore to keep the neutral initialisation **σ_raw = 0.0** (and colour_raw = 0.0, so c = sigmoid(0) = 0.5) that `VoxelGrid` already uses, rather than initialising “empty” voxels at a large negative logit. This is the course’s general rule in practice: start activations near their neutral point, because the derivative of the squashing function is largest there and the optimiser retains a usable gradient from the first step.


## 4. AR app, the occlusion decision and integration (A4)


### 4.1 Asset and app: Pusaka3D — Candi Siwa AR Explainer


The Lab 3 deliverable is **Pusaka3D — Candi Siwa Prambanan AR Explainer** in `ar_app/`. It uses my own **Candi Siwa (Prambanan) low-poly blockout** `mymodel (1).obj` (409 vertices, 594 triangles; OBJ header specifies 1 unit = 30.92 m, real size ≈ 47 m tall × 34 m wide) that I authored for Module 3/4 coursework. `ar_app/make_siwa_glb.py` (using `pygltflib`) converts it into a self-contained glTF binary: it computes flat-shaded normals, assigns four height-based stone/gold materials (`kaki_candi`, `tubuh_candi`, `atap_bertingkat`, `ratna_puncak`), and scales the model by 0.328947 m/unit so the 1.52-unit blockout becomes a **0.50 m tall × 0.447 m wide tabletop miniature** (real Candi Siwa is 47 m tall; 0.50 m is a deliberate AR tabletop scale, not a claim about the monument’s true size). The output is `ar_app/assets/candi_siwa.glb` (49.3 KB, 594 triangles), loaded with `ar`, `ar-modes="webxr scene-viewer quick-look"`, `ar-scale="fixed"` and `ar-placement="floor"`.


`make_siwa_glb.py` also writes `ar_app/assets/hotspots.json`: five bilingual (English/Indonesian) hotspots positioned on real model surfaces with outward `data-normal` values, plus provenance and source notes. `app.js` injects them as `<model-viewer>` hotspot children, drives the info panel, the EN/ID toggle (which re-renders an open panel immediately) and a quiz mode; the page has a visible provenance footer.


**Table 8. The five bilingual hotspots on the Candi Siwa miniature.**

| ID | Name (EN / ID) | Placement & normal | Educational focus |
| --- | --- | --- | --- |
| `base` | Base (kaki candi) / Kaki Candi | +z face of the stepped base; normal (0, 0, 1) | Bhurloka, the earthly realm; ~34 m-wide foundation |
| `penampil` | Stairs & projecting porch / Tangga & Penampil | Recessed +z porch face; normal (0, 0, 1) | Projecting porch and stairways on four sides |
| `body` | Main body (tubuh candi / garbhagriha) / Tubuh Candi (Garbhagriha) | +x face of the square body; normal (1, 0, 0) | Bhuvarloka; inner chamber housing the Shiva statue |
| `roof` | Tiered roof (atap bertingkat) / Atap Bertingkat | +z face of the receding tiers; normal (0, 0, 1) | Svarloka; rows of small corner stupas (ratna) |
| `stupa` | Crown finial (ratna) / Ratna Puncak | Apex; normal (0, 1, 0) | Vertical axis; ~47 m total height of the real temple |


### 4.2 Automated verification: verify_ar_app.py


`ar_app/verify_ar_app.py [base_url]` drives a real headless Chromium through Playwright (390×800 viewport, WebGL via SwiftShader) and checks the page end-to-end up to the OS-level AR handoff. It passed **ALL CHECKS PASSED (15 ok)** against both the local server (`http://localhost:8743`) and the live GitHub Pages URL. The 15 checks are: (1) `<model-viewer>` element exists; (2) model reported loaded; (3) model reported visible/rendered; (4) a real WebGL `<canvas>` exists inside the viewer; (5) `src` is `assets/candi_siwa.glb`; (6) `ar` is enabled and `ar-scale="fixed"`; (7) five hotspots were injected from `hotspots.json`; (8) the AR launch button exists; (9) the info panel and quiz banner are **inside** `<model-viewer>` with `pointer-events: auto` (the DOM Overlay regression check); (10) clicking a hotspot opens the info panel with the expected title and text; (11) toggling language refreshes the already-open panel from “Crown finial (ratna)” to “Ratna Puncak”; (12) quiz mode picks a target; (13) no uncaught JavaScript errors; (14) all five hotspots have opacity 1.0 at the default orbit; (15) at a rear orbit (215°) the face-mounted hotspots dim to ≤ 0.25 while the apex stays at 1.0. The script deliberately stops before entering WebXR, because headless Chromium cannot start an AR session — the physical device test below is the evidence for the AR session itself.


![Figure 5. Automated desktop/headless evidence from verify_ar_app.py: (a) overview with the 0.50 m Candi Siwa model and five hotspot markers; (b) info panel in English after tapping the crown-finial hotspot; (c) quiz mode prompting the user to tap a named part.](report_figures/fig5_ar_desktop.png)

*Figure 5. Automated desktop/headless evidence from verify_ar_app.py: (a) overview with the 0.50 m Candi Siwa model and five hotspot markers; (b) info panel in English after tapping the crown-finial hotspot; (c) quiz mode prompting the user to tap a named part.*


### 4.3 Physical device test and an on-device bug fixed for WebXR AR


I tested the live GitHub Pages URL on **29 December 2026** on a **Samsung Galaxy A50 (`SM-A505F`) running Android, in Chrome 159.0.8154.112**. Opening `https://jugeres.github.io/Grafkom-Modul-5/ar_app/` over HTTPS (a secure context is required for WebXR AR) and tapping **“View in your space (AR)”** launched a WebXR AR session: the camera feed showed my desk and laptop, and the 0.50 m Candi Siwa miniature appeared sitting on the desk at tabletop scale, with its five hotspot `+` markers pinned to the model.


The first on-device test exposed a real bug: the hotspot `+` markers were tappable, but tapping one showed **no info panel** during AR. The cause was the DOM Overlay rule of WebXR: during an AR session `<model-viewer>` becomes the DOM Overlay root, so only its own descendants are composited over the camera feed and receive taps. `#info-panel` and `#quiz-banner` were siblings *outside* `<model-viewer>`, so they were invisible in AR even though they worked in the normal desktop page. Commit `4e9ab0e` moved both elements inside `<model-viewer>`’s default slot and restored `pointer-events: auto; z-index: 10` on them; I also added the DOM Overlay layout check to `verify_ar_app.py` so the regression cannot silently return. After redeploying, the live A50 test was repeated and **tapping a hotspot in AR now shows its info panel over the camera feed** — see Figure 6(b).


![Figure 6. Physical AR evidence on the Samsung Galaxy A50 (SM-A505F), Chrome 159.0.8154.112: (a) the WebXR AR camera view with the 0.50 m Candi Siwa miniature placed on the desk; (b) after the DOM Overlay fix (commit 4e9ab0e), tapping a hotspot shows its info panel inside the AR view.](report_figures/fig7_device_evidence.png)

*Figure 6. Physical AR evidence on the Samsung Galaxy A50 (SM-A505F), Chrome 159.0.8154.112: (a) the WebXR AR camera view with the 0.50 m Candi Siwa miniature placed on the desk; (b) after the DOM Overlay fix (commit 4e9ab0e), tapping a hotspot shows its info panel inside the AR view.*


### 4.4 Decision with a written prediction: hotspot occlusion


**Prediction, written before testing.** I predicted that the **`penampil` (stairs & projecting porch)** hotspot would be the hardest for `<model-viewer>` to keep unoccluded, because it sits on a recessed front (+z) face beneath the overhanging tiered roof; as the camera rotates away from the front/side, it should dim before the others. I expected the overhang to hide it first.


**Test.** I rotated the model through known orbits in the headless browser and recorded the computed opacity of every hotspot. At the default orbit (`35deg 72deg 0.95m`) all five hotspots are fully visible (opacity 1.0). At the rear orbit (`215deg 72deg 0.95m`), `base`, `penampil`, `body` and `roof` all drop to opacity 0.25 while the upward-facing apex `stupa` stays at 1.0. An additional side check at `125deg` left only `body` (the +x face) and `stupa` visible.


**Reconciliation.** The prediction was only partly right. `penampil` is indeed dimmed from the rear and side, but at the default front view it is **not** occluded by the roof overhang, and the reason it dims is not geometric ray-cast occlusion at all: `<model-viewer>` decides hotspot visibility by comparing each hotspot’s `data-normal` with the direction to the camera. When the normal points away from the viewer the element fades toward `--min-hotspot-opacity` (0.25 here). Because four hotspots are mounted on +z or +x faces and only `stupa` points up (+y), any rear view dims those four and keeps the apex visible. The roof never enters the calculation. This corrected my mental model of the feature: `<model-viewer>` hotspots are **normal-facing** annotations, not occlusion-tested pins. Making `penampil` stay visible from more angles would require placing hotspots on additional faces (or duplicating it per side), not just moving it lower.


### 4.5 Limitations: concrete conditions under which this AR app would need to change


- **A model too large or complex for a phone GPU** — a high-poly, 4K-textured Module 3 export (hundreds of thousands of triangles or uncompressed textures) would strain mobile memory and frame rate, so it would need decimation, LODs, KTX2/Draco compression and tighter texture budgets before AR (the current 0.50 m, 594-triangle flat-shaded blockout is trivial for a phone).
- **A part that must be visible from inside the model** — the real garbhagriha chamber and inner statue are hidden behind the outer walls, and the surface-mounted hotspots all face outward, so an interior tour would need a cutaway/interior mesh, clipping planes, or a button that swaps to a sectioned view.
- **A user on a browser without WebXR support** — iOS Safari (Quick Look/USDZ path) or desktop browsers cannot start the WebXR AR path; the page would need a tested USDZ export and Quick Look fallback (and Scene Viewer on Android) plus a clear non-AR 3D view, since plain HTTP LAN origins can silently fail to launch AR on some Android devices.


### 4.6 Integration: how Module 3/4 assets would slot into the same AR page


To replace the procedural Candi Siwa miniature with my Module 3 textured model or Module 4 rigged/animated scene, I would export the asset as a self-contained **glTF/GLB** (baking PBR textures, normals and any animation clips into the binary) and drop it in as `src` in `<model-viewer>`; what changes is the asset pipeline and content: file format and compression (Draco/KTX2), real-world scale and `ar-scale` metadata (for a monument either an intentionally miniature tabletop scale or a documented true-scale mode), hotspot positions and normals re-authored in the new model’s local coordinates (using `<model-viewer>`’s editor or the mesh surface coordinates), material/triangle budgets for mobile, and — for a Module 4 rig — selecting `animation-name` and adding autoplay/trigger controls; what does **not** change is the HTML/JS shell itself: the `<model-viewer>` element with its AR attributes, the `app.js` hotspot-injection/info-panel/quiz/language logic, the CSS theme, and the GitHub Pages HTTPS hosting. The shell was written to read hotspots from JSON and the model from one `src` path, so swapping assets is a data-and-export task, not a rewrite.


### 4.7 Reflection: what <model-viewer> took off my hands — and what it did not


Using `<model-viewer>` moved a surprising amount of AR plumbing off my plate. The component handled the **WebXR session lifecycle** itself — detecting `navigator.xr`, requesting an immersive-ar session, compositing the model into the camera passthrough, hit-testing the floor for `ar-placement="floor"`, and keeping the miniature anchored as the phone moves. It also supplied **cross-platform handoff** through one attribute: `ar-modes="webxr scene-viewer quick-look"` lets Android fall back to Scene Viewer (and iOS to Quick Look with a USDZ export) without me writing platform-specific app code. It parsed my GLB, applied PBR materials with neutral environment lighting (`environment-image="neutral"`, `exposure="0.8"`), gave me touch orbit/pinch controls for the non-AR view, and provided the hotspot slot mechanism (`slot="hotspot-…"`, `data-position`, `data-normal`) with normal-based fade and visibility events. Shipping was just static files on GitHub Pages over HTTPS — no native build, no server, no plugin.


What it did **not** do was decide whether the experience was correct. The educational content — five bilingual texts and their surface placement — and its UNESCO grounding were mine. **Real-world scale** was mine: I chose a deliberate 0.50 m tabletop miniature (not the real 47 m) and computed the 0.328947 scale and `ar-scale="fixed"`; the component honours the number I give it but cannot know whether that number makes sense for a desk. **Provenance** is not something the runtime can assert: that the model came from my own Module 3/4 OBJ, was converted by `make_siwa_glb.py` and uses no downloaded asset had to be recorded in `hotspots.json`, `README.md` and the app footer. **Hotspot placement** — positions on actual surfaces and outward normals — was hand-authored; the component fades by normal, not geometric occlusion, so it does not tell me whether a pin is logically “occluded” from a user’s route around the model. Most sharply, the **WebXR DOM Overlay** bug was mine to find and fix: `<model-viewer>` gave me an AR session, but my info panel lived outside it and therefore vanished on the phone until I moved it inside the viewer. The division is clear: `<model-viewer>` abstracts the AR session, rendering and platform handoff; content correctness, scale, provenance, hotspot placement and UI integration remain the developer’s job.


## 5. Limitations and threats to validity


The work is honest about what it does and does not demonstrate:


- **Lab 1 capture is smaller and harder than the brief asks.** 10 photos instead of 15–30, backlit, low-texture subject, plain white desk, mixed portrait/landscape orientation, and WhatsApp stripped EXIF and downscaled the working copies. The originals preserve EXIF and confirm the camera, but they were not used to reconstruct the bottle. The pinhole ray uses a centred principal point, square pixels and zero lens distortion; it is a first-order estimate, not a calibrated camera solve.
- **Lab 2 reconstruction is a deliberately small stand-in for real NeRF.** It uses the deterministic analytic scene (extended with my three-tier side shrine), 20×16 px renders, eight views, a 12³ voxel grid with nearest-voxel lookup, no trilinear interpolation, no positional encoding, no neural network and no view-dependent colour. Its PSNR values are useful for comparing the buggy/fixed models and the σ_raw initialisations under identical conditions; they are not comparable with real NeRF results on photographs. The 14.32 dB novel view reflects the coarse grid as much as the limited views.
- **No real nerfstudio / COLMAP / GPU run was performed.** This host has no CUDA GPU or real capture pipeline; the nerfstudio discussion in Section 1.3 comes from reading its Camera Models and Nerfacto documentation, not from running `ns-train`. That extension remains optional reading/exercise work.
- **Lab 3 asset is a low-poly blockout, not a photogrammetry or AI-generated replacement.** It has 594 flat-shaded triangles and four materials, no carved reliefs or textures; its educational content is intentionally general and cites UNESCO. Its 0.50 m tabletop scale is a deliberate interaction choice for sitting on a desk, not a true-scale representation of the 47 m monument.
- **Verification coverage.** `verify_ar_app.py` checks everything up to the WebXR handoff in headless Chromium; the AR session itself was tested on one physical Android device (Samsung Galaxy A50, Chrome 159.0.8154.112). No iOS Quick Look test, no multi-device lighting/tracking stress test, and no formal measurement of marker drift were done; the screenshots are evidence of the tested path, not a guarantee across devices.
- **Provenance check is proposed, not yet wired into CI.** The README field and per-asset manifest are described in Section 1.4(c); implementing the lint script and workflow is the next hardening step.


**What I would do next.** Calibrate the A50 intrinsics and lens distortion with a checkerboard or use COLMAP poses; capture 20–30 sharp, textured frames around the Stevia bottle and run nerfstudio’s `ns-train nerfacto` on a GPU machine to compare against the toy pipeline; add a face-by-face hotspot set (or a small rotation-aware marker system) to handle occlusion; export a USDZ variant for iOS Quick Look; and wire the provenance lint into CI.


## 6. Reproducibility and viva readiness (A5)


### 6.1 Clean-clone transcript


A fresh clone of `https://github.com/Jugeres/Grafkom-Modul-5` was made in a temporary directory on Windows and run with a new virtual environment. The recorded code commit is **`0ca715f`**; all later commits in this repository change documentation only. The clean-clone commands were:


**Listing 2. Clean-clone command sequence (Windows PowerShell).**

```text
git clone https://github.com/Jugeres/Grafkom-Modul-5.git repo
cd repo
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe lab1_pinhole.py
.venv\Scripts\python.exe ar_app\make_siwa_glb.py
.venv\Scripts\python.exe tests.py
.venv\Scripts\python.exe capture.py
.venv\Scripts\python.exe fit_nerf_toy.py
cd ar_app
..\.venv\Scripts\python.exe -m http.server 8743
```


A note on the brief’s `python make_temple_glb.py` step: that script belongs to the starter procedural temple and is kept only for reference. The Lab 3 asset in this submission is built by `ar_app/make_siwa_glb.py`, which is the equivalent asset-build step for my own Candi Siwa model; the clean clone confirms it recreates `candi_siwa.glb` and `hotspots.json` byte-for-byte from the committed OBJ.


The clean-clone run succeeded at every step: `CLONE_EXIT=0 COMMIT=0ca715f`; `pip install -q -r requirements.txt` exited 0; `lab1_pinhole.py` reproduced the ray `(0.1629, −0.1222, −0.9790)`; `make_siwa_glb.py` wrote `candi_siwa.glb` (49.3 KB, 594 triangles) and 5 hotspots; `tests.py` printed **ALL CHECKS PASSED (17 ok)**; `capture.py` regenerated the eight views; `fit_nerf_toy.py` reported training PSNR 20.43 dB, novel-view PSNR 14.32 dB and MSE 0.13648 → 0.00963; and `python -m http.server 8743` served `index.html` with **HTTP 200**, content-length 3409 and the string “Candi Siwa” present. The full transcript is reproduced in Appendix A and saved at `docs/report_figures/clean_clone_transcript.txt`. Running `ar_app/verify_ar_app.py` (an optional Playwright install) passed **15/15** checks against both localhost and the live URL. The “Verified” line now recorded in `README.md` is:


> **README.md — Verified line**
>
> Verified (2026-12-29, Windows + Python 3.12.3 + NumPy 2.6.0): fresh clone of https://github.com/Jugeres/Grafkom-Modul-5 (commit 0ca715f) → pip install -r requirements.txt → python lab1_pinhole.py → python ar_app/make_siwa_glb.py → python tests.py ALL CHECKS PASSED (17 ok) → python -m http.server 8743 serves the app (HTTP 200); verify_ar_app.py 15/15 locally and on the live GitHub Pages URL; physical WebXR AR PASSED on a Samsung Galaxy A50 (SM-A505F), Chrome 159.0.8154.112, including hotspot info panel in AR.


### 6.2 Hosted AR app URL and device test


**Table 9. Deliverable URLs, hosting and physical device result.**

| Item | Result |
| --- | --- |
| Public repository | https://github.com/Jugeres/Grafkom-Modul-5 |
| Hosted AR app | https://jugeres.github.io/Grafkom-Modul-5/ar_app/  (root redirects to `ar_app/`) |
| Hosting requirements | GitHub Pages over HTTPS (secure context required for WebXR AR); `.nojekyll` included |
| Physical device test | Samsung Galaxy A50 (`SM-A505F`), Android, Chrome 159.0.8154.112, 29 Dec 2026 |
| What was observed | WebXR AR session launched from “View in your space (AR)”; 0.50 m Candi Siwa placed on desk; 5 hotspots pinned; after DOM Overlay fix, tapping a hotspot shows the info panel in AR |
| Evidence files | `docs/evidence/ar_samsung_a50_webxr_tableside.jpg` (AR camera view), `ar_samsung_a50_webxr_infopanel.jpg` (info panel in AR), `ar_samsung_a50_3d_hotspots.jpg` (3D hotspot view) |


### 6.3 Viva walkthrough: one commit, two key questions


**Commit to walk: `4e9ab0e` — “fix(ar): move info panel + quiz banner inside model-viewer for WebXR DOM Overlay”.** In `ar_app/index.html`, `<aside id="info-panel">` and `<div id="quiz-banner">` were moved from sibling elements outside `<model-viewer>` into its default slot (the same element that hosts the `ar-button` slot and is the WebXR DOM Overlay root). `ar_app/style.css` gives those panels `pointer-events: auto; z-index: 10` so they remain clickable on top of the model. `ar_app/verify_ar_app.py` gained a regression check asserting both nodes are `viewer.contains(...)` descendants with computed `pointer-events: auto`. Walking this commit tells the story of the entire Lab 3 bug: found on the A50, diagnosed as a DOM Overlay scope issue, fixed in two files, guarded by a test, redeployed and re-verified on the phone (Figure 6).


**Table 10. Viva question bank with concise answers.**

| Question | Answer |
| --- | --- |
| Why this activation function here? | Density uses σ = softplus(σ_raw) = ln(1 + e^{σ_raw}) so σ is always positive; α = 1 − e^{−σδ} must lie in (0, 1), and negative σ would give α < 0 (transmittance > 1, non-physical energy gain). softplus is smooth and differentiable, with derivative sigmoid(σ_raw). At σ_raw = 0 it starts at ln 2 ≈ 0.693 — non-zero and with a healthy gradient (0.5); starting at −5 crushes the gradient by sigmoid(−5) ≈ 0.0067 (§12.1). Colour uses c = sigmoid(c_raw) to stay in (0, 1) with derivative c(1 − c), maximal at c = 0.5 (neutral grey). Both keep the optimiser variables unconstrained while enforcing physical constraints through fixed differentiable squashing. |
| What happens if this model had a hole a ray could pass all the way through? | Volume rendering needs no special case: samples inside the hole have σ ≈ 0, so α ≈ 0, weight ≈ 0, and transmittance passes through unchanged. The final colour is C = Σ T_i α_i c_i + T_N c_bg; if the ray exits without hitting density, T_N ≈ 1 and the pixel is essentially the background colour. Unlike a z-buffer, there is no “hit” test. If the hole is bounded, samples on the far inner wall still contribute after the hole according to the remaining transmittance. In a learned grid, the hole is only reconstructed correctly if some training view sees through it; otherwise the grid may hallucinate density/floaters there, which is why view coverage matters. |
| Why was training-view PSNR alone insufficient evidence? | It measures fit on the views the optimiser already saw (optimisation), not generalisation to new views. The buggy 2-view grid actually scored higher on training views (20.81 dB vs 19.30 dB) yet scored 9.34 dB vs 11.99 dB on the held-out 190° view, because two views 20° apart underconstrain the 3D scene. Only a genuinely held-out view exposes the failure. |
| How do you know the hand-derived gradient is correct without autograd? | tests.py compares it against central finite differences of the actual forward renderer (ε = 1e-4) on random voxels: max\|err\| = 4.89e-11 against a 1e-6 threshold. Dropping the suffix/background term on purpose makes the same check fail with max\|err\| = 1.91e-01, proving the test detects real mistakes rather than passing by construction. |
| Why nearest-voxel instead of trilinear? What would trilinear change? | Nearest-voxel lookup makes the backward pass a simple scatter-add that can be derived and verified by hand; it is also why our 12³ grid looks blocky. Trilinear interpolation would distribute each sample’s gradient across 8 neighbouring voxels and blend their density/colour, producing smoother renders at the cost of a more involved chain rule. Real NeRF/Instant-NGP uses trilinear/hash-grid features, an MLP and positional encoding. |
| Why did the experiment use sigma_raw = 0 as the default? | It is the neutral point of softplus: σ = ln 2 > 0 with gradient factor sigmoid(0) = 0.5. The pitfall experiment shows that σ_raw = −5 ends at MSE 0.05917 versus 0.01697 for 0.0 under identical settings — the crushed gradient stalls learning. |
| Why does AR require HTTPS? | WebXR and camera/device sensors require a secure context. GitHub Pages serves the app over HTTPS, so the A50 could launch WebXR AR; plain HTTP on a LAN IP can silently fail to start AR on Android. |


### 6.4 Quick commands for the live defense


**Listing 3. Live viva commands (from repo root).**

```text
.venv\Scripts\python.exe tests.py                 # -> ALL CHECKS PASSED (17 ok)
.venv\Scripts\python.exe break_gradient_demo.py  # -> max|err| = 1.91e-01 (fails as intended)
.venv\Scripts\python.exe nerf_bug.py             # -> buggy 9.34 dB vs fixed 11.99 dB (+2.65 dB)
.venv\Scripts\python.exe experiment_pitfalls.py  # -> -5.0: 0.05917 vs 0.0: 0.01697
.venv\Scripts\python.exe ar_app\verify_ar_app.py http://localhost:8743   # local server first
# open https://jugeres.github.io/Grafkom-Modul-5/ar_app/ on the A50 -> View in your space (AR)
```


---


## Appendix A. Full clean-clone transcript


Captured on Windows PowerShell on 29 December 2026 from a fresh clone of commit `0ca715f`. Note: the command used to build the Lab 3 model is `ar_app/make_siwa_glb.py`, our replacement for the starter’s `make_temple_glb.py`.


**Clean-clone transcript (`docs/report_figures/clean_clone_transcript.txt`).**

```text
Clean-clone transcript — Module 5 — 2026-12-29
Host: Windows laptop, PowerShell; Python 3.12.3
Clone source: https://github.com/Jugeres/Grafkom-Modul-5.git (commit 0ca715f)

> git clone https://github.com/Jugeres/Grafkom-Modul-5.git repo
Cloning into 'repo'...
CLONE_EXIT=0  COMMIT=0ca715f

> python -m venv .venv
> .venv\Scripts\python.exe -m pip install -r requirements.txt
PIP_EXIT=0

> .venv\Scripts\python.exe lab1_pinhole.py
Lab 1 capture (WhatsApp, EXIF stripped): 10 photos in ...\repo\data\lab1_stevia_capture
  stevia_01.jpeg  1200x1600  portrait  exif_tags=0
  stevia_02.jpeg  1200x1600  portrait  exif_tags=0
  stevia_03.jpeg  1200x1600  portrait  exif_tags=0
  stevia_04.jpeg  1600x1200  landscape  exif_tags=0
  stevia_05.jpeg  1200x1600  portrait  exif_tags=0
  stevia_06.jpeg  1600x1200  landscape  exif_tags=0
  stevia_07.jpeg  1600x1200  landscape  exif_tags=0
  stevia_08.jpeg  1600x1200  landscape  exif_tags=0
  stevia_09.jpeg  1200x1600  portrait  exif_tags=0
  stevia_10.jpeg  1200x1600  portrait  exif_tags=0

Lab 1 originals (full EXIF): 11 photos in ...\repo\data\lab1_stevia_original
  20261229_104645.jpg  4032x3024  orient_tag=6.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104659.jpg  4032x3024  orient_tag=8.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104705.jpg  4032x3024  orient_tag=8.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104712.jpg  4032x3024  orient_tag=8.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104715.jpg  4032x3024  orient_tag=3.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104719.jpg  4032x3024  orient_tag=3.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104721.jpg  4032x3024  orient_tag=3.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104724.jpg  4032x3024  orient_tag=3.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104727.jpg  4032x3024  orient_tag=3.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104734.jpg  4032x3024  orient_tag=6.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)
  20261229_104741.jpg  4032x3024  orient_tag=6.0  samsung SM-A505F  f=3.93 mm (26.0 mm eq)

Samsung Galaxy A50 pinhole estimate (EXIF-verified)
  device = SM-A505F, native FocalLength = 3.93 mm, FocalLengthIn35mmFilm = 26.0 mm
  image = stevia_02.jpeg (1200x1600), diagonal = 2000.0 px
  f_px = 1201.85 px, principal point = (600.0, 800.0)
  original frame 4032x3024: diagonal = 5040.0 px, f_px = 3028.66 px
  pixel (u,v) = (800, 950)
  unnormalised camera-space direction = (0.1664, -0.1248, -1.0000)
  normalised direction                = (0.1629, -0.1222, -0.9790)
  ||normalised|| = 1.000000

> .venv\Scripts\python.exe ar_app\make_siwa_glb.py
source: ...\repo\mymodel (1).obj (409 vertices, 594 triangles)
scale: 0.328947 m/unit -> 0.50 m high, 0.447 m wide
wrote ...\repo\ar_app\assets\candi_siwa.glb (49.3 KB, 594 triangles)
wrote ...\repo\ar_app\assets\hotspots.json (5 hotspots)

> .venv\Scripts\python.exe tests.py
[ok] E1 pinhole ray, camera-space (unnormalised) (0.8): got=np.float64(0.8) want=0.8
[ok] E1 pinhole ray, camera-space (unnormalised) (0.0): got=np.float64(-0.0) want=0.0
[ok] E1 pinhole ray, camera-space (unnormalised) (-1.0): got=np.float64(-1.0) want=-1.0
[ok] E1 pinhole ray, normalised (0.625): got=np.float64(0.6246950475544243) want=0.625
[ok] E1 pinhole ray, normalised (0.0): got=np.float64(-0.0) want=0.0
[ok] E1 pinhole ray, normalised (-0.781): got=np.float64(-0.7808688094430303) want=-0.781
[ok] E1 normalised ray has unit length: got=0.9999999999999999 want=1.0
[ok] E2 volume-render weights (0.5): got=np.float64(0.5) want=0.5
[ok] E2 volume-render weights (0.25): got=np.float64(0.25) want=0.25
[ok] E2 volume-render weights (0.25): got=np.float64(0.25) want=0.25
[ok] E2 background weight: got=np.float64(0.0) want=0.0
[ok] E2 weights + background sum to 1: got=1.0 want=1.0
[ok] E2 final pixel colour (0.5): got=np.float64(0.5) want=0.5
[ok] E2 final pixel colour (0.25): got=np.float64(0.25) want=0.25
[ok] E2 final pixel colour (0.25): got=np.float64(0.25) want=0.25
[ok] analytic vs finite-difference gradient, max|err| = 4.89e-11
[ok] 8-view vs 2-view novel-view PSNR gap = 2.65 dB (want > 1.0 dB)

ALL CHECKS PASSED (17 ok)

> .venv\Scripts\python.exe capture.py
wrote 8 views to ...\repo\data\pusaka_capture
  view_000.ppm  angle=  0 deg  pos=[3.0, 1.0, 0.0]
  view_045.ppm  angle= 45 deg  pos=[2.121, 1.0, 2.121]
  view_090.ppm  angle= 90 deg  pos=[0.0, 1.0, 3.0]
  view_135.ppm  angle=135 deg  pos=[-2.121, 1.0, 2.121]
  view_180.ppm  angle=180 deg  pos=[-3.0, 1.0, 0.0]
  view_225.ppm  angle=225 deg  pos=[-2.121, 1.0, -2.121]
  view_270.ppm  angle=270 deg  pos=[-0.0, 1.0, -3.0]
  view_315.ppm  angle=315 deg  pos=[2.121, 1.0, -2.121]

> .venv\Scripts\python.exe fit_nerf_toy.py
Training a 12^3 voxel grid on 8 views (20x16 px, 32 samples/ray), lr=100.0, 800 iters ...
  iter    0   train MSE = 0.13648
  iter  200   train MSE = 0.02129
  iter  400   train MSE = 0.01436
  iter  600   train MSE = 0.01134
  iter  799   train MSE = 0.00963
mean training-view PSNR = 20.43 dB
held-out novel view (22.5 deg, between two training views): PSNR = 14.32 dB
wrote out/novel_view_target.ppm, out/novel_view_predicted.ppm, out/novel_view_diff_x4.ppm

> .venv\Scripts\python.exe -m http.server 8743   (started in repo\ar_app)
> Invoke-WebRequest http://localhost:8743/index.html
HTTP 200  content-length=3409  contains_Candi_Siwa=True

Note: ar_app/verify_ar_app.py (Playwright, optional dependency) also passed
15/15 checks against both http://localhost:8743 and the live GitHub Pages
URL https://jugeres.github.io/Grafkom-Modul-5/ar_app/.
```


## Appendix B. References and sources


1. [Module 5 brief] “Module 5: AI Graphics — NeRF, World Models & AR”, Computer Graphics Practicum, S1 Informatika, Universitas Muhammadiyah Surabaya, `Module5_EN.pdf`, pp. 24–28 (Lab Activities 1–3, Analysis Assignment A1–A5).
2. nerfstudio, “Camera Models” (Perspective, Fisheye, Equirectangular, Distortion Parameters: [k1, k2, k3, k4] and [p1, p2]), https://docs.nerf.studio/nerfology/model_components/visualize_cameras.html (accessed 29 Dec 2026).
3. nerfstudio, “Nerfacto” (pose refinement, per-image appearance conditioning, proposal sampling, scene contraction, hash encoding), https://docs.nerf.studio/nerfology/methods/nerfacto.html (accessed 29 Dec 2026).
4. Ted Litchfield, “ArtStation will allow artists to opt out of AI programs using their creations, but concerns remain”, PC Gamer, 17 December 2022, https://www.pcgamer.com/artstation-will-allow-artists-to-opt-out-of-ai-programs-using-their-creations-but-concerns-remain/ (accessed 29 Dec 2026).
5. Claire Voon, “Could the Nefertiti Scan Be a Hoax — and Does that Matter?”, Hyperallergic, 9 March 2016, https://hyperallergic.com/could-the-nefertiti-scan-be-a-hoax-and-does-that-matter/ (accessed 29 Dec 2026).
6. Staatliche Museen zu Berlin, “Response to the Alleged ‘Nefertiti Hack’ at the Neues Museum”, 9 March 2016, https://www.smb.museum/en/whats-new/detail/response-to-the-alleged-nefertiti-hack-at-the-neues-museum/ (accessed 29 Dec 2026).
7. UNESCO World Heritage Centre, “Prambanan Temple Compounds”, https://whc.unesco.org/en/list/642/ (educational source cited in hotspots.json; accessed 29 Dec 2026).
8. Google, “Annotations” (`<model-viewer>` hotspots: `slot="hotspot-…"`, `data-position`, `data-normal`, visibility/opacity), https://modelviewer.dev/examples/annotations/index.html (accessed 29 Dec 2026).
9. Project repository: https://github.com/Jugeres/Grafkom-Modul-5 — files `README.md`, `lab1_pinhole.py`, `ray_generator.py`, `volume_render.py`, `nerf_toy.py`, `capture.py`, `fit_nerf_toy.py`, `nerf_bug.py`, `break_gradient_demo.py`, `experiment_pitfalls.py`, `tests.py`, `ar_app/make_siwa_glb.py`, `ar_app/index.html`, `ar_app/app.js`, `ar_app/style.css`, `ar_app/verify_ar_app.py`.
