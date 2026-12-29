# Modul 5 — Grafika AI: NeRF, World Model & Augmented Reality

**Laporan Akhir — Praktikum Lab 1–3 dan Tugas Analisis A1–A5 (Bahasa Indonesia)**

- **Penulis:** Raza Afzal (Afzal)
- **Program studi:** S1 Informatika, Semester 5 — Fakultas Teknik, Universitas Muhammadiyah Surabaya
- **Mata kuliah:** Grafika Komputer / Computer Graphics (25MP7716G030)
- **Tanggal:** 29 Desember 2026
- **Repositori:** https://github.com/Jugeres/Grafkom-Modul-5
- **AR app live:** https://jugeres.github.io/Grafkom-Modul-5/ar_app/

> Versi Bahasa Indonesia dari `docs/REPORT.md` / `docs/REPORT.docx`. Data, angka, kode, referensi, dan transkrip clean-clone sama dengan versi Inggris.

---

## 1. Capture dan ray pinhole manual (A1)


### 1.1 Capture: 10 foto Stevia, plus 11 original terverifikasi EXIF


Untuk Lab 1 saya memotret subjek saya sendiri — botol **Stevia** 15 ml — di ruangan dengan cahaya dari belakang (backlit) di atas meja putih polos menggunakan **Samsung Galaxy A50 (`SM-A505F`)**. Set capture kerja berisi 10 foto yang diarsipkan di `data/lab1_stevia_capture/stevia_01.jpeg` … `stevia_10.jpeg` (6 portrait 1200×1600 px dan 4 landscape 1600×1200 px). Karena file dikirim lewat WhatsApp, setiap file diterima **dalam ukuran yang diperkecil dan seluruh metadata EXIF-nya hilang** (`exif_tags = 0` pada kesepuluh file). Agar kalibrasi kamera tetap bisa diverifikasi dan bukan sekadar ditebak, 11 file JPEG asli 4032×3024 diarsipkan berdampingan di `data/lab1_stevia_original/`; kesebelasnya membawa EXIF utuh: `Make = samsung`, `Model = SM-A505F`, `FocalLength = 3.93 mm`, `FocalLengthIn35mmFilm = 26 mm`, dengan tag orientasi 3, 6, atau 8.


**Tabel 1. Capture Lab 1 secara ringkas.**

| Properti | Capture kerja (`lab1_stevia_capture/`) | Original (`lab1_stevia_original/`) |
| --- | --- | --- |
| File | 10 JPEG: `stevia_01.jpeg` … `stevia_10.jpeg` | 11 JPEG: `20261229_1046xx.jpg` … |
| Resolusi | 1200×1600 (6 portrait), 1600×1200 (4 landscape) | 4032×3024 (semua), portrait lewat orientasi EXIF |
| EXIF | hilang karena WhatsApp (`exif_tags = 0` di setiap file) | EXIF utuh; semua sepakat soal model dan focal length |
| Perangkat / optik | disimpulkan dari file original | Samsung SM-A505F; 3.93 mm native, ekuivalen 26 mm full-frame |
| Pemakaian di laporan ini | ray pinhole manual pada `stevia_02.jpeg` | memverifikasi perangkat dan focal length ekuivalen 26 mm |


**Batasan yang terdokumentasi.** Modul merekomendasikan 15–30 foto yang tersebar di rentang sudut seluas mungkin. Hanya 10 foto yang layak yang berhasil disimpan: ruangan backlit, subjeknya satu botol kecil berlabel dengan sedikit tekstur, dan meja putih polos nyaris tanpa fitur untuk dicocokkan. Frame portrait dan landscape bercampur. Karena itu file original resolusi penuh terutama disimpan sebagai bukti kalibrasi; rekonstruksi Lab 2 memakai scene analitik deterministik yang dijelaskan di Section 2 (sebuah penyimpangan yang didokumentasikan dari capture ponsel sungguhan), alih-alih berpura-pura bahwa 10 foto terkompresi tanpa pose kamera ini adalah capture NeRF yang lengkap.


![Gambar 1. Piksel terpilih (u, v) = (800, 950) pada stevia_02.jpeg (1200×1600), di sisi kanan label botol Stevia. Crosshair beranotasi menandai piksel yang ray ruang kameranya diturunkan secara manual di Section 1.2.](report_figures/fig1_stevia_ray.png)

*Gambar 1. Piksel terpilih (u, v) = (800, 950) pada `stevia_02.jpeg` (1200×1600), di sisi kanan label botol Stevia. Crosshair beranotasi menandai piksel yang ray ruang kameranya diturunkan secara manual di Section 1.2.*


### 1.2 Ray pinhole manual dan konfirmasi dengan ray_generator.py


Model kameranya adalah kamera pinhole Module 3 yang dijalankan terbalik. Ruang kamera menghadap ke −z dengan +x ke kanan dan +y ke atas; koordinat gambar v membesar ke bawah, sehingga suku vertikalnya bertanda minus. Untuk piksel (u, v), focal length fx = fy = f dalam piksel, dan principal point (cx, cy), arah ruang kamera yang belum dinormalisasi adalah `d = ((u − cx)/f, −(v − cy)/f, −1)`. Karena WhatsApp menghapus data kalibrasi, saya memakai asumsi standar principal point di tengah (cx = w/2, cy = h/2) dan piksel persegi, dengan f diturunkan dari focal length ekuivalen full-frame 26 mm di EXIF dan diagonal gambar. Pada sensor full-frame 35 mm diagonalnya √(36² + 24²) = 43.2666 mm, sehingga f_px = (26 / 43.2666) × diagonal_px.


**Tabel 2. Perhitungan ray pinhole manual untuk piksel (800, 950) pada `stevia_02.jpeg`.**

| Langkah | Ekspresi | Hasil |
| --- | --- | --- |
| Gambar dan diagonal | 1200×1600; √(1200² + 1600²) | 2000.0 px |
| Focal length dalam piksel | f = (26 / 43.2666) × 2000 | 1201.85 px (fx = fy) |
| Principal point | (w/2, h/2) | (600.0, 800.0) px |
| Piksel terpilih | sisi kanan label botol | (u, v) = (800, 950) |
| Komponen x | (800 − 600) / 1201.85 | +0.16641 |
| Komponen y | −(950 − 800) / 1201.85 | −0.12481 |
| Komponen z | kamera menghadap −z | −1.00000 |
| Ray belum dinormalisasi `d` | (x, y, z) | (0.1664, −0.1248, −1.0000) |
| Panjang ‖d‖ | √(0.16641² + 0.12481² + 1²) | 1.02141 |
| Ray ternormalisasi `d/‖d‖` | (0.16641, −0.12481, −1) / 1.02141 | **(0.1629, −0.1222, −0.9790)** |
| Cek silang resolusi penuh | 4032×3024 → diagonal 5040 px; f = (26 / 43.2666) × 5040 | f_px = 3028.66 px (arah yang sama) |


Dengan minimal tiga angka desimal seperti yang diminta, raynya adalah **(0.163, −0.122, −0.979)**. `lab1_pinhole.py` melakukan aritmetika yang sama dan memanggil `ray_generator.pixel_to_camera_dir(u, v, f_px, f_px, cx, cy)` secara langsung; fungsinya mengembalikan vektor yang identik. Output perintah yang relevan:


**Listing 1. Konfirmasi dengan ray_generator.py (dijalankan dari clean clone; transkrip lengkap di Appendix A).**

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


Kecocokannya eksak hingga presisi floating-point; manifest `data/lab1_stevia_capture/capture_manifest.json` mencatat piksel, kedua vektor, principal point, dan blok verifikasi EXIF. Dua detail implementasi perlu dipegang lurus saat viva: `pixel_to_camera_dir()` memakai koordinat piksel persis seperti yang diberikan, sedangkan `generate_rays(width, height, …)` yang dibatch mengambil sampel pusat piksel (u + 0.5, v + 0.5) pada grid teratur dan menormalisasi setiap arah; lalu `camera_to_world_ray()` merotasi arah ruang kamera dengan rotasi camera-to-world dan memasangkannya dengan posisi kamera sebagai origin.


### 1.3 Membaca nerfstudio: bedanya representasi kamera dengan ray_generator.py


`ray_generator.py` mengimplementasikan kamera **pinhole ideal** yang sengaja minimal. Satu focal length (atau fx/fy) dan satu principal point dipakai bersama oleh setiap piksel; tidak ada distorsi lensa; setiap gambar dijelaskan oleh satu transformasi rigid camera-to-world dan posisi kamera. Setiap ray lewat piksel (u, v) adalah garis lurus dari origin yang sama dengan arah ((u − cx)/fx, −(v − cy)/fy, −1), dirotasi ke ruang dunia lalu dinormalisasi. Ini persis model proyeksi Module 3 yang dibalik, dan hanya inilah yang dibutuhkan renderer mainan karena scene analitiknya dirender dengan pinhole yang sama dengan yang dipakai untuk merekonstruksinya.


nerfstudio merepresentasikan kamera jauh lebih umum. Dokumentasi “Camera Models”-nya menunjukkan tiga tipe kamera — **perspective, fisheye, dan equirectangular** — masing-masing menghasilkan pola ray yang berbeda di seluruh gambar. Bahkan kamera perspective-nya bukan sekadar pinhole: ia mendukung **model distorsi per-kamera dengan enam parameter**, `[k1, k2, k3, k4]` untuk distorsi radial dan `[p1, p2]` untuk distorsi tangensial, yang diterapkan per piksel sebelum proyeksi pinhole. Setiap gambar juga membawa intrinsik, koefisien distorsi, dan pose camera-to-world-nya sendiri (biasanya diestimasi oleh COLMAP/SfM dan disimpan berdampingan dengan gambar). Metode **Nerfacto** di nerfstudio melangkah lebih jauh: ia secara eksplisit mencantumkan **camera pose refinement**, per-image appearance conditioning, proposal sampling, scene contraction, dan hash encoding sebagai komponennya. Dokumentasi pose refinement mencatat bahwa pose dari ponsel (misalnya capture Record3D) sering tidak sempurna, dan pose yang tidak sejajar menghasilkan artefak berkabut serta hilangnya ketajaman dan detail — sehingga kameranya sendiri dioptimasi bersama scene.


Kamera ponsel sungguhan membutuhkan model yang lebih kaya ini karena dua alasan. Pertama, lensa ponsel ekuivalen 26 mm adalah lensa wide-angle pendek: garis lurus di dekat tepi gambar membengkok secara terukur, yang bisa dimodelkan oleh distorsi radial `k1…k4` (dan decentering, `p1, p2`) tetapi tidak oleh pinhole. Pinhole yang dicocokkan ke piksel tanpa koreksi distorsi akan memberikan arah ray yang salah secara sistematis, terbesar di tepi gambar — tempat overlap multi-view paling informatif — dan galat itu berubah menjadi blur, ghosting, dan pose drift saat rekonstruksi. Kedua, capture ponsel dilakukan sambil dipegang, dari perangkat yang auto-exposure dan auto-focus sehingga pose dan kecerahan tiap gambar bervariasi; pose refinement dan appearance conditioning menyerap sisa galat pose serta perubahan eksposur alih-alih memaksa scene menjelaskan semuanya. Model fisheye/equirectangular mencakup mode capture yang sama sekali tidak valid dengan satu pinhole. Jadi perhitungan Lab 1 saya adalah estimasi orde pertama yang valid di bawah asumsi pinhole ideal; ia adalah hand-check yang tepat untuk satu piksel, tetapi rekonstruksi produksi akan mengalibrasi dan mengoreksi distorsi kameranya seperti yang dilakukan nerfstudio.


### 1.4 Akurasi itu penting: provenance dan consent setelah ArtStation (2022) dan Nefertiti (2016)


Dua insiden menunjukkan bahwa provenance dan consent adalah bagian dari pipeline grafis, bukan administrasi yang ditambahkan belakangan.


**ArtStation, Desember 2022.** Pada pertengahan Desember 2022, pengguna situs portofolio milik Epic, ArtStation, memprotes gambar-gambar hasil AI yang muncul di halaman trending dengan memenuhi halaman itu dengan logo anti-AI rancangan ilustrator Alexander Nanitchkov. Pada **17 Desember 2022**, PC Gamer (Ted Litchfield) melaporkan bahwa ArtStation akan mengizinkan pengguna menandai karya individual dengan tag HTML “NoAI”, atau mengaktifkan pengaturan itu untuk seluruh portofolio, dan telah memperbarui terms of service agar melarang platform otomatis memakai karya yang ditandai. Laporan itu juga mencatat bahwa penegakannya belum jelas dan kekhawatiran banyak seniman tetap ada — tagnya bersifat opt-in, bukan default. **(a) Apa yang berubah:** seniman mulai memperlakukan penanda consent/opt-out eksplisit (NoAI) sebagai bagian normal dari mempublikasikan karya, dan ketentuan platform secara formal mengakui batas antara karya buatan manusia dan pemakaian untuk pelatihan AI, meskipun deteksi dan penegakannya masih diperdebatkan.


**Nefertiti, 2016.** Pada Februari 2016 seniman Nora Al-Badri dan Jan Nikolai Nelles mengklaim telah memindai patung dada Nefertiti secara diam-diam di Neues Museum Berlin dan merilis model 3D-nya sebagai *The Other Nefertiti*. Pada **9 Maret 2016** Staatliche Museen zu Berlin menerbitkan “Response to the Alleged ‘Nefertiti Hack’ at the Neues Museum”, yang menyatakan bahwa museum belum menerima permintaan apa pun untuk memakai scan Trigon Art tahun 2008 yang sudah ada, bahwa museum sedang menyelidiki bagaimana seniman menghasilkan model mereka, dan bahwa meskipun pengunjung pada umumnya boleh memotret atau memindai pameran tanpa peralatan yang mengganggu, setiap pemakaian komersial memerlukan izin tertulis. Pada hari yang sama Hyperallergic (Claire Voon, “Could the Nefertiti Scan Be a Hoax — and Does that Matter?”) melaporkan bahwa muncul pertanyaan apakah scan yang dirilis itu asli atau tidak. **(a) Apa yang berubah:** museum dan komunitas warisan budaya kini memperlakukan data scan sebagai aset dengan rantai custody — siapa yang memindai, atas izin apa, dan di bawah lisensi apa — dan rilis tanpa izin dianggap masalah etis dan hukum, bukan data “terbuka” yang netral.


**(b) Baris provenance persis di README.md saya** untuk aset Lab 3 adalah:


> Asset provenance: ar_app/assets/candi_siwa.glb + hotspots.json — converted by ar_app/make_siwa_glb.py from mymodel (1).obj (Candi Siwa Prambanan low-poly blockout authored by Afzal for Module 3/4 coursework); no third-party/downloaded model or texture; educational text based on UNESCO World Heritage Centre, Prambanan Temple Compounds (whc.unesco.org/en/list/642/).


Catatan provenance yang setara disimpan di dalam `ar_app/assets/hotspots.json` (field `provenance` dan `sources`) dan dinyatakan di footer halaman aplikasi, sehingga provenance ikut terbawa bersama asetnya, bukan hanya hidup di satu dokumen.


**(c) Satu pengecekan otomatis yang bisa menangkap baris provenance yang hilang sebelum dirilis.** Tempat paling andal adalah CI lint: workflow GitHub Actions (`.github/workflows/provenance.yml`) menjalankan `scripts/check_provenance.py` kecil pada setiap push dan pull request. Skrip gagal dengan exit code non-nol kecuali (i) `README.md` memuat baris tidak kosong yang diawali `Asset provenance:`, (ii) setiap file di bawah `ar_app/assets/` (model, `hotspots.json`, tekstur) tercantum di manifest wajib `assets_provenance.json` dengan field `author`, `license`, `source_url`, dan `conversion_script` yang tidak kosong, dan (iii) tidak ada aset tak tercantum yang direferensikan oleh `ar_app/index.html`. Karena GitHub Pages men-deploy dari repositori yang sama, lint yang merah memblokir kondisi rusak sebelum bisa live. Ini langsung menyasar §12.6 brief (“merilis aset hasil AI atau hasil scan tanpa catatan lisensi”): build tidak bisa lolos selama masih ada aset yang dikirim tanpa asal-usul yang tercatat.


## 2. Renderer from-scratch, verifikasi gradien dan scene extension sendiri (A2)


### 2.1 Implementasi khusus NumPy dan Contoh E1–E2


Ray generator (`ray_generator.py`), kompositing volume rendering (`volume_render.py`), dan renderer terdiferensiasi mainan dengan backward pass yang diturunkan manual (`nerf_toy.py`) memakai **NumPy dan pustaka standar Python saja** — tidak ada PyTorch, JAX, atau autograd di mana pun. `tests.py` mereproduksi Contoh E1 dan E2 persis; angkanya — bukan sekadar “passed” — ditunjukkan di bawah.


**Tabel 3. Contoh E1–E2 yang direproduksi oleh tests.py (run clean-clone).**

| Contoh | Kuantitas | Ekspektasi | Output tests.py (angka kunci) |
| --- | --- | --- | --- |
| E1 | Ray ruang kamera untuk piksel (400, 240), f = 100 px, principal point (320, 240) | (0.8, 0, −1) | `[ok] (0.8): got=0.8`; `(0.0): got=-0.0`; `(-1.0): got=-1.0` |
| E1 | Ray ternormalisasi | (0.625, 0, −0.781) | didapat `0.6246950475544243`, `-0.0`, `-0.7808688094430303`; panjang `0.9999999999999999` |
| E2 | Bobot kompositing, tiga sampel (α = 0.5, 0.5, 1) | (0.5, 0.25, 0.25), background 0.0 | bobot `0.5`, `0.25`, `0.25`; bobot background `0.0`; bobot + background = `1.0` |
| E2 | Warna piksel akhir (sampel merah, hijau, biru) | (0.5, 0.25, 0.25) | `(0.5, 0.25, 0.25)` — setiap kanal dicek |


Aritmetikanya cukup pendek untuk dicek dengan mata. Untuk E1, x = (400 − 320)/100 = 0.8, y = −(240 − 240)/100 = 0, dan z = −1, sehingga ray belum ternormalisasi adalah (0.8, 0, −1). Normanya √(0.8² + 0² + 1²) = √1.64 = 1.2806, menghasilkan ray ternormalisasi (0.625, 0, −0.781). Untuk E2, sampel pertama memiliki transmitansi T₁ = 1 dan α₁ = 0.5, jadi w₁ = 0.5 dan sisa transmitansinya 0.5. Sampel kedua memiliki T₂ = 0.5, α₂ = 0.5, jadi w₂ = 0.25 dan T₃ = 0.25. Sampel ketiga adalah permukaan opak keras (α₃ = 1), jadi w₃ = 0.25 dan transmitansi setelahnya 0. Ketiga bobot ditambah bobot background nol berjumlah 1, dan warna akhirnya 0.5·merah + 0.25·hijau + 0.25·biru = (0.5, 0.25, 0.25).


### 2.2 Pengecekan gradien finite-difference dan “sengaja dirusak”


`nerf_toy.backward_grid()` diturunkan secara manual: untuk setiap sampel k, turunan warna hasil render terhadap α_k adalah kontribusi sampel itu sendiri dikurangi jumlah semua yang ada di belakangnya (yang diskalakan), karena menaikkan α_k juga menghalangi lebih banyak cahaya yang datang kemudian. Implementasinya membangun suku “segala sesuatu di belakang saya” dengan satu reverse cumulative sum, lalu menurunkan rantai lewat α = 1 − e^{−σδ}, aktivasi softplus untuk densitas, dan aktivasi sigmoid untuk warna. Karena tidak ada pustaka autograd, pengecekan independennya bersifat numerik: `tests.py` membuat `VoxelGrid` 4³ ber-seed dengan nilai raw density dan colour acak, merender gambar 4×3 (8 sampel per ray) dari kamera sembarang, dan membandingkan gradien analitik untuk enam voxel acak (densitas plus ketiga kanal warna) dengan central finite difference dari renderer forward yang sesungguhnya pada ε = 1×10⁻⁴.


Lalu `break_gradient_demo.py` menjalankan perbandingan yang sama terhadap backward pass yang sengaja dirusak dengan menghapus suku suffix/background — berpura-pura bahwa menaikkan opasitas suatu sampel tidak menghalangi apa pun di belakangnya. Hasilnya:


**Tabel 4. Verifikasi gradien: pengecekan sesungguhnya dan backward pass yang sengaja dirusak.**

| Pengecekan | Backward pass yang dipakai | Mismatch terburuk max\|err\| | Ambang | Hasil |
| --- | --- | --- | --- | --- |
| test_backward_matches_finite_difference | `backward_grid` penuh (suku suffix ikut dihitung) | **4.89 × 10⁻¹¹** | < 1 × 10⁻⁶ | Lulus — 7 orde besaran di bawah ambang |
| break_gradient_demo.py | `backward_grid` tanpa suku suffix + background | **1.91 × 10⁻¹** | < 1 × 10⁻⁶ | Gagal dengan jelas, sesuai harapan (~5 orde di atas ambang) |


Kenapa ini membuktikan pengecekannya punya “gigi”: sisi finite-difference tidak pernah membaca rumus analitik — ia hanya memanggil renderer forward, menggeser satu parameter sedikit, dan mengukur perubahan loss-nya. Jika backward pass melewatkan kontribusi yang nyata (di sini, oklusi semua yang berada di belakang sampel k), turunan numerik dan analitik akan berselisih sebesar suku yang dilewatkan itu. Menghapus suku suffix menggeser galat terburuk dari 4.89 × 10⁻¹¹ ke 1.91 × 10⁻¹, jadi pengecekan yang sama yang meloloskan kode benar juga menolak kode rusak secara tegas; run yang hijau adalah bukti tentang rumusnya, bukan tautologi.


### 2.3 Scene extension sendiri dan rekonstruksi 8-view


Saya memperluas `nerf_toy.scene_density_color` dengan bentuk orisinal: `_SIDE_SHRINE_TIERS`, sebuah **candi perwara tiga tingkat** (stupa kecil) dengan palet terakota-ke-emas yang hangat. Ia berdiri di sudut teras dasar candi utama pada (x, z) = (0.78, 0.78), di luar tapak tingkat 2 tetapi di dalam tapak dasar, sehingga terbaca sebagai bangunan kecil terpisah di samping candi, bukan bagian dari atapnya. `capture.py` meregenerasi capture cincin 8-view deterministik yang telah di-commit untuk scene yang diperluas: 20×16 px, field of view 50°, 32 sampel per ray, near/far = 1/5, radius kamera 3.0 dan tinggi 1.0, pada sudut 0°, 45°, …, 315° (gambar PPM plus `poses.json` di `data/pusaka_capture/`).


`fit_nerf_toy.py` lalu melatih `VoxelGrid` 12³ (12³ × 4 = 6.912 nilai raw yang bisa dipelajari: satu densitas dan tiga kanal warna per voxel) selama 800 iterasi dengan learning rate 100, dan mengevaluasi view yang benar-benar held-out pada 22.5° — tepat di antara view latih 0° dan 45°.


**Tabel 5. Rekonstruksi Lab 2 untuk scene yang diperluas (candi utama + candi samping tiga tingkat).**

| Metrik | Hasil |
| --- | --- |
| Training MSE, iterasi 0 → 799 | 0.13648 → 0.00963 |
| Rata-rata PSNR view latih | **20.43 dB** |
| PSNR novel view held-out (22.5°) | **14.32 dB** |


![Gambar 2. Novel view held-out Lab 2 pada 22.5° dengan candi samping yang ditambahkan: target analitik, gambar prediksi dari grid voxel 12³ terlatih, dan selisih absolut yang diperbesar 4×. Gambar prediksi memulihkan massa candi bertingkat dan candi sudut yang kecil; residu terpusat di tepi siluet dan tingkat-tingkat halus.](report_figures/fig2_novel_view.png)

*Gambar 2. Novel view held-out Lab 2 pada 22.5° dengan candi samping yang ditambahkan: target analitik, gambar prediksi dari grid voxel 12³ terlatih, dan selisih absolut yang diperbesar 4×. Gambar prediksi memulihkan massa candi bertingkat dan candi sudut yang kecil; residu terpusat di tepi siluet dan tingkat-tingkat halus.*


Candi samping terlihat di prediksi novel view (blok kecil berwarna hangat di samping siluet utama), mengonfirmasi bahwa bentuk yang ditambahkan benar-benar terwakili oleh view yang ditangkap dan ikut direkonstruksi, bukan diabaikan. Jarak antara 20.43 dB di view latih dan 14.32 dB di view tak terlihat mencerminkan setup yang sengaja sangat kecil: grid voxel terdekat 12³ (tanpa interpolasi trilinear), tanpa positional encoding atau jaringan saraf, kehalusan warna keabu-abuan yang tetap, dan hanya delapan view. Sudut held-out-nya adalah uji interpolasi (di antara dua view latih), jadi 14.32 dB adalah demonstrasi mekanisme yang wajar, bukan hasil NeRF yang kompetitif.


## 3. Diagnosis dan perbaikan, dengan bukti (A3)


### 3.1 Bug: view latih terlalu sedikit dan terlalu mirip (`nerf_bug.py`)


`nerf_bug.py` menahan arsitektur, seed, learning rate, jumlah iterasi, dan view evaluasi tetap, lalu hanya memvariasikan view latihnya. **BUGGY** dilatih pada 2 view di 0° dan 20° (baseline 20° — nyaris sudut pandang yang sama). **FIXED** dilatih pada 8 view setiap 45° mengelilingi cincin penuh (0°, 45°, …, 315°). Keduanya memakai grid voxel 12³, learning rate 100, dan 500 iterasi, dan keduanya dievaluasi pada novel view held-out yang sama di **190°**, jauh dari gugus sempit pasangan buggy.


**Tabel 6. Hasil diagnosis-dan-perbaikan pada novel view held-out 190°.**

| Model | View latih | Rata-rata PSNR view latih | PSNR novel view held-out (190°) |
| --- | --- | --- | --- |
| BUGGY | 2 view: 0°, 20° (baseline 20°) | 20.81 dB — cocok dengan yang dilihatnya | **9.34 dB** — floaters / kolaps |
| FIXED | 8 view: cincin 45° | 19.30 dB | **11.99 dB** |
| Peningkatan |  |  | **+2.65 dB** (ambang uji: > 1.0 dB) |


**Apakah saya akan mencurigai ada masalah hanya dari kurva training dan PSNR view latih? Tidak.** Itulah inti latihannya. Rata-rata PSNR view latih model buggy 2-view adalah **20.81 dB — malah lebih tinggi daripada model fixed yang 19.30 dB** — dan training MSE-nya turun ke nilai rendah. Angka-angka itu hanya mengatakan bahwa optimiser berhasil mencocokkan dua gambar yang diberikan. Dengan hanya dua view yang terpisah 20°, masalah rekonstruksinya sangat underconstrained: banyak medan densitas 3D berbeda bisa mereproduksi kedua gambar itu nyaris persis sambil menaruh densitas di tempat yang tidak pernah teramati — itulah arti “floaters” di sini. PSNR view latih mengukur optimasi pada data yang sudah dilihat; tidak ada bukti tentang novel view di dalamnya. Grid 2-view itu pada dasarnya menghafal dua fotonya, dan ia membayarnya di sisi objek yang tak pernah terlihat.


### 3.2 Bukti bahwa menyebarkan view memperbaikinya


Ketika set latih disebar mengelilingi cincin penuh, PSNR novel view held-out 190° naik dari **9.34 dB menjadi 11.99 dB — peningkatan +2.65 dB**, nyaman di atas ambang > 1 dB yang diminta brief. `tests.py` mengodekan ini sebagai regression test (`8-view vs 2-view novel-view PSNR gap = 2.65 dB (want > 1.0 dB)`). Perhatikan trade-off-nya: rata-rata PSNR view latih model fixed lebih rendah (19.30 vs 20.81 dB) karena satu grid 12³ yang kasar kini harus berkompromi di delapan view alih-alih overfitting ke dua view. Kecocokan training yang lebih rendah dengan novel view yang +2.65 dB lebih baik adalah perilaku yang justru kita inginkan — perbaikannya meningkatkan generalisasi, bukan skor di set latih.


![Gambar 3. Novel view held-out 190°: target analitik, rekonstruksi buggy 2-view (0° dan 20°, 9.34 dB) yang menunjukkan hasil kolaps/floaters, dan rekonstruksi fixed 8-view cincin penuh (11.99 dB). Menyebarkan view memulihkan struktur candi dan candi samping dari sudut yang tidak pernah dilihat satu pun foto latih.](report_figures/fig3_view_coverage.png)

*Gambar 3. Novel view held-out 190°: target analitik, rekonstruksi buggy 2-view (0° dan 20°, 9.34 dB) yang menunjukkan hasil kolaps/floaters, dan rekonstruksi fixed 8-view cincin penuh (11.99 dB). Menyebarkan view memulihkan struktur candi dan candi samping dari sudut yang tidak pernah dilihat satu pun foto latih.*


### 3.3 Perbaikan yang didorong satu pitfall (§12.1): gradien terhimpit dari inisialisasi σ_raw terlalu negatif


Dari perbaikan yang ditawarkan, saya memilih §12.1, pitfall gradien terhimpit (crushed gradient). Densitas direparameterisasi sebagai σ = softplus(σ_raw) = ln(1 + e^{σ_raw}), sehingga dσ/dσ_raw = sigmoid(σ_raw). Menginisialisasi densitas yang bisa dipelajari pada σ_raw = −5 terlihat seperti tebakan “hampir kosong” yang wajar, tetapi softplus(−5) ≈ 0.0067 dan pengali gradiennya sigmoid(−5) ≈ 0.0067 sekitar 150× lebih kecil daripada pada σ_raw = 0 (sigmoid(0) = 0.5). Setiap pembaruan densitas terhimpit sejak langkah 0, sehingga training terlihat macet meskipun gradiennya tidak benar-benar nol. `experiment_pitfalls.py` melatih grid 12³ yang sama pada cincin 8-view (learning rate 100, 300 iterasi, seed sama) dari empat nilai awal σ_raw:


**Tabel 7. Eksperimen pitfall §12.1: σ_raw awal versus konvergensi (8 view, lr = 100, 300 iterasi).**

| σ_raw awal | softplus(σ_raw) di awal | Faktor gradien sigmoid(σ_raw) | Training MSE, iter 0 → akhir |
| --- | --- | --- | --- |
| −5.0 (terhimpit) | 0.0067 | 0.0067 | 0.10946 → **0.05917** (macet) |
| −2.0 | 0.1269 | 0.1192 | 0.06981 → 0.02055 |
| **0.0 (netral — default VoxelGrid)** | 0.6931 (= ln 2) | 0.5000 | 0.13648 → **0.01697** (akhir terbaik) |
| +2.0 | 2.1269 | 0.8808 | 0.15197 → 0.02485 |


![Gambar 4. Training MSE versus iterasi untuk σ_raw awal ∈ {−5, −2, 0, +2}. Kurva −5.0 (gradien terhimpit) tetap jauh di atas kurva netral 0.0; inisialisasi di titik ekstrem merugikan konvergensi.](report_figures/fig4_pitfall_sigma_init.png)

*Gambar 4. Training MSE versus iterasi untuk σ_raw awal ∈ {−5, −2, 0, +2}. Kurva −5.0 (gradien terhimpit) tetap jauh di atas kurva netral 0.0; inisialisasi di titik ekstrem merugikan konvergensi.*


Eksperimennya mengonfirmasi §12.1 secara numerik: mulai dari σ_raw = −5.0 berakhir di MSE **0.05917**, sekitar **3.5× lebih buruk** daripada start netral 0.0 yang mencapai **0.01697**, dan terlihat mendatar selama 300 iterasi; −2.0 dan +2.0 juga berakhir lebih buruk daripada 0.0. Jadi perbaikan yang bisa dilakukan adalah mempertahankan inisialisasi netral **σ_raw = 0.0** (dan colour_raw = 0.0, sehingga c = sigmoid(0) = 0.5) yang sudah dipakai `VoxelGrid`, alih-alih menginisialisasi voxel “kosong” pada logit negatif besar. Ini adalah aturan umum mata kuliah dalam praktik: mulai aktivasi di dekat titik netralnya, karena turunan fungsi squashing-nya paling besar di situ dan optimiser mempertahankan gradien yang berguna sejak langkah pertama.


## 4. Aplikasi AR, keputusan occlusion dan integrasi (A4)


### 4.1 Aset dan aplikasi: Pusaka3D — Candi Siwa AR Explainer


Deliverable Lab 3 adalah **Pusaka3D — Candi Siwa Prambanan AR Explainer** di `ar_app/`. Ia memakai **blockout low-poly Candi Siwa (Prambanan)** buatan saya sendiri, `mymodel (1).obj` (409 vertex, 594 segitiga; header OBJ menyatakan 1 unit = 30.92 m, ukuran nyata ≈ tinggi 47 m × lebar 34 m), yang saya buat untuk coursework Module 3/4. `ar_app/make_siwa_glb.py` (memakai `pygltflib`) mengonversinya menjadi biner glTF mandiri: menghitung normal flat-shaded, memberi empat material batu/emas berdasarkan ketinggian (`kaki_candi`, `tubuh_candi`, `atap_bertingkat`, `ratna_puncak`), dan menskalakan model sebesar 0.328947 m/unit sehingga blockout 1.52 unit menjadi **miniatur meja setinggi 0.50 m × lebar 0.447 m** (Candi Siwa asli setinggi 47 m; 0.50 m adalah skala meja AR yang sengaja dipilih, bukan klaim tentang ukuran asli monumennya). Outputnya `ar_app/assets/candi_siwa.glb` (49.3 KB, 594 segitiga), dimuat dengan `ar`, `ar-modes="webxr scene-viewer quick-look"`, `ar-scale="fixed"`, dan `ar-placement="floor"`.


`make_siwa_glb.py` juga menulis `ar_app/assets/hotspots.json`: lima hotspot dwibahasa (Inggris/Indonesia) yang diposisikan di permukaan model sesungguhnya dengan nilai `data-normal` mengarah keluar, plus catatan provenance dan sumber. `app.js` menyuntikkannya sebagai anak hotspot `<model-viewer>`, menggerakkan info panel, tombol ganti bahasa EN/ID (yang langsung merender ulang panel yang sedang terbuka), dan mode kuis; halamannya punya footer provenance yang terlihat.


**Tabel 8. Lima hotspot dwibahasa pada miniatur Candi Siwa.**

| ID | Nama (EN / ID) | Penempatan & normal | Fokus edukatif |
| --- | --- | --- | --- |
| `base` | Base (kaki candi) / Kaki Candi | sisi +z dari dasar bertingkat; normal (0, 0, 1) | Bhurloka, alam duniawi; fondasi selebar ~34 m |
| `penampil` | Stairs & projecting porch / Tangga & Penampil | sisi +z penampil yang menjorok ke dalam; normal (0, 0, 1) | Penampil dan tangga di keempat sisi |
| `body` | Main body (tubuh candi / garbhagriha) / Tubuh Candi (Garbhagriha) | sisi +x dari tubuh candi yang persegi; normal (1, 0, 0) | Bhuvarloka; ruang dalam yang menyimpan arca Siwa |
| `roof` | Tiered roof (atap bertingkat) / Atap Bertingkat | sisi +z dari tingkat yang makin ke atas; normal (0, 0, 1) | Svarloka; barisan stupa sudut kecil (ratna) |
| `stupa` | Crown finial (ratna) / Ratna Puncak | puncak; normal (0, 1, 0) | Sumbu vertikal; tinggi total candi asli ~47 m |


### 4.2 Verifikasi otomatis: verify_ar_app.py


`ar_app/verify_ar_app.py [base_url]` menggerakkan Chromium headless sungguhan lewat Playwright (viewport 390×800, WebGL via SwiftShader) dan memeriksa halaman dari awal sampai akhir hingga serah terima AR di tingkat OS. Skrip lulus **ALL CHECKS PASSED (15 ok)** baik terhadap server lokal (`http://localhost:8743`) maupun URL GitHub Pages yang live. Kelima belas pengecekannya: (1) elemen `<model-viewer>` ada; (2) model dilaporkan termuat; (3) model dilaporkan terlihat/dirender; (4) ada `<canvas>` WebGL sungguhan di dalam viewer; (5) `src` adalah `assets/candi_siwa.glb`; (6) `ar` aktif dan `ar-scale="fixed"`; (7) lima hotspot disuntikkan dari `hotspots.json`; (8) tombol peluncur AR ada; (9) info panel dan quiz banner berada **di dalam** `<model-viewer>` dengan `pointer-events: auto` (pengecekan regresi DOM Overlay); (10) mengklik hotspot membuka info panel dengan judul dan teks yang diharapkan; (11) mengganti bahasa menyegarkan panel yang sudah terbuka dari “Crown finial (ratna)” menjadi “Ratna Puncak”; (12) mode kuis memilih target; (13) tidak ada galat JavaScript yang tak tertangkap; (14) kelima hotspot beropasitas 1.0 pada orbit default; (15) pada orbit belakang (215°) hotspot yang menempel di sisi muka meredup ke ≤ 0.25 sementara puncaknya tetap 1.0. Skrip sengaja berhenti sebelum masuk WebXR, karena Chromium headless tidak bisa memulai sesi AR — uji perangkat fisik di bawah inilah bukti untuk sesi AR-nya sendiri.


![Gambar 5. Bukti otomatis desktop/headless dari verify_ar_app.py: (a) tampilan penuh dengan model Candi Siwa 0.50 m dan lima penanda hotspot; (b) info panel dalam bahasa Inggris setelah mengetuk hotspot ratna puncak; (c) mode kuis yang meminta pengguna mengetuk bagian bernama.](report_figures/fig5_ar_desktop.png)

*Gambar 5. Bukti otomatis desktop/headless dari verify_ar_app.py: (a) tampilan penuh dengan model Candi Siwa 0.50 m dan lima penanda hotspot; (b) info panel dalam bahasa Inggris setelah mengetuk hotspot ratna puncak; (c) mode kuis yang meminta pengguna mengetuk bagian bernama.*


### 4.3 Uji perangkat fisik dan bug on-device yang diperbaiki untuk WebXR AR


Saya menguji URL GitHub Pages yang live pada **29 Desember 2026** di **Samsung Galaxy A50 (`SM-A505F`) berbasis Android, di Chrome 159.0.8154.112**. Membuka `https://jugeres.github.io/Grafkom-Modul-5/ar_app/` lewat HTTPS (secure context wajib untuk WebXR AR) dan mengetuk **“View in your space (AR)”** meluncurkan sesi WebXR AR: feed kamera menampilkan meja dan laptop saya, dan miniatur Candi Siwa 0.50 m muncul duduk di atas meja dalam skala meja, dengan lima penanda `+` hotspot terpasang di modelnya.


Uji on-device pertama memunculkan bug nyata: penanda `+` hotspot bisa diketuk, tetapi mengetuknya **tidak menampilkan info panel** selama AR. Penyebabnya aturan DOM Overlay di WebXR: selama sesi AR, `<model-viewer>` menjadi root DOM Overlay, sehingga hanya keturunan elemen itu sendiri yang dikomposit di atas feed kamera dan menerima ketukan. `#info-panel` dan `#quiz-banner` adalah sibling *di luar* `<model-viewer>`, jadi keduanya tak terlihat di AR meskipun berfungsi di halaman desktop biasa. Commit `4e9ab0e` memindahkan kedua elemen itu ke dalam slot default `<model-viewer>` dan mengembalikan `pointer-events: auto; z-index: 10` padanya; saya juga menambahkan pengecekan tata letak DOM Overlay ke `verify_ar_app.py` agar regresinya tidak bisa kembali diam-diam. Setelah deploy ulang, uji A50 live diulang dan **mengetuk hotspot di AR sekarang menampilkan info panel-nya di atas feed kamera** — lihat Gambar 6(b).


![Gambar 6. Bukti AR fisik di Samsung Galaxy A50 (SM-A505F), Chrome 159.0.8154.112: (a) tampilan kamera WebXR AR dengan miniatur Candi Siwa 0.50 m diletakkan di meja; (b) setelah perbaikan DOM Overlay (commit 4e9ab0e), mengetuk hotspot menampilkan info panel di dalam tampilan AR.](report_figures/fig7_device_evidence.png)

*Gambar 6. Bukti AR fisik di Samsung Galaxy A50 (SM-A505F), Chrome 159.0.8154.112: (a) tampilan kamera WebXR AR dengan miniatur Candi Siwa 0.50 m diletakkan di meja; (b) setelah perbaikan DOM Overlay (commit 4e9ab0e), mengetuk hotspot menampilkan info panel di dalam tampilan AR.*


### 4.4 Keputusan dengan prediksi tertulis: occlusion hotspot


**Prediksi, ditulis sebelum pengujian.** Saya memprediksi bahwa hotspot **`penampil` (tangga & penampil)** adalah yang paling sulit dijaga `<model-viewer>` agar tidak terhalang, karena ia berada di sisi depan (+z) yang menjorok ke dalam di bawah atap bertingkat yang menggantung; saat kamera berputar menjauhi depan/samping, ia harusnya meredup lebih dulu daripada yang lain. Saya memperkirakan overhang ataplah yang menyembunyikannya lebih dulu.


**Pengujian.** Saya merotasi model melewati orbit yang diketahui di browser headless dan mencatat opasitas terhitung setiap hotspot. Pada orbit default (`35deg 72deg 0.95m`) kelima hotspot terlihat penuh (opasitas 1.0). Pada orbit belakang (`215deg 72deg 0.95m`), `base`, `penampil`, `body`, dan `roof` semuanya turun ke opasitas 0.25 sementara puncak `stupa` yang menghadap ke atas tetap 1.0. Pengecekan samping tambahan pada `125deg` hanya menyisakan `body` (sisi +x) dan `stupa` yang terlihat.


**Rekonsiliasi.** Prediksinya hanya sebagian benar. `penampil` memang meredup dari belakang dan samping, tetapi pada tampilan depan default ia **tidak** terhalang oleh overhang atap, dan alasan ia meredup sama sekali bukan oklusi ray-cast geometris: `<model-viewer>` menentukan visibilitas hotspot dengan membandingkan `data-normal` tiap hotspot dengan arah ke kamera. Ketika normalnya membelakangi penonton, elemennya memudar menuju `--min-hotspot-opacity` (0.25 di sini). Karena empat hotspot terpasang di sisi +z atau +x dan hanya `stupa` yang mengarah ke atas (+y), pandangan belakang mana pun akan meredupkan keempatnya dan membiarkan puncaknya terlihat. Atapnya sama sekali tidak masuk hitungan. Ini mengoreksi model mental saya tentang fitur tersebut: hotspot `<model-viewer>` adalah anotasi yang **menghadap berdasarkan normal**, bukan pin yang diuji oklusi. Agar `penampil` tetap terlihat dari lebih banyak sudut, hotspot harus ditempatkan di sisi tambahan (atau diduplikasi per sisi), bukan sekadar diturunkan posisinya.


### 4.5 Batasan: kondisi konkret yang menuntut aplikasi AR ini berubah


- **Model yang terlalu besar atau kompleks untuk GPU ponsel** — ekspor Module 3 berpolygon tinggi dan bertekstur 4K (ratusan ribu segitiga atau tekstur tak terkompresi) akan membebani memori dan frame rate ponsel, jadi perlu desimasi, LOD, kompresi KTX2/Draco, dan anggaran tekstur yang lebih ketat sebelum masuk AR (blockout flat-shaded 0.50 m dengan 594 segitiga sekarang ini ringan bagi ponsel).
- **Bagian yang harus terlihat dari dalam model** — ruang garbhagriha asli dan arca di dalamnya tersembunyi di balik dinding luar, dan semua hotspot yang menempel di permukaan menghadap keluar, jadi tur interior membutuhkan mesh cutaway/interior, clipping plane, atau tombol yang berganti ke tampilan potongan.
- **Pengguna di browser tanpa dukungan WebXR** — iOS Safari (jalur Quick Look/USDZ) atau browser desktop tidak bisa memulai jalur WebXR AR; halamannya perlu ekspor USDZ teruji dan fallback Quick Look (serta Scene Viewer di Android) plus tampilan 3D non-AR yang jelas, karena origin HTTP LAN polos bisa gagal diam-diam meluncurkan AR di sebagian perangkat Android.


### 4.6 Integrasi: bagaimana aset Module 3/4 masuk ke halaman AR yang sama


Untuk mengganti miniatur Candi Siwa prosedural dengan model bertekstur Module 3 atau scene ber-rig/beranimasi Module 4 saya, saya akan mengekspor asetnya sebagai **glTF/GLB** mandiri (mem-bake tekstur PBR, normal, dan klip animasi ke dalam biner) lalu menaruhnya sebagai `src` di `<model-viewer>`; yang berubah adalah pipeline dan konten asetnya: format file dan kompresi (Draco/KTX2), skala dunia nyata dan metadata `ar-scale` (untuk monumen: entah skala meja yang sengaja mini atau mode skala asli yang terdokumentasi), posisi dan normal hotspot yang ditulis ulang di koordinat lokal model baru (memakai editor `<model-viewer>` atau koordinat permukaan mesh), anggaran material/segitiga untuk mobile, dan — untuk rig Module 4 — memilih `animation-name` serta menambah kontrol autoplay/pemicu; yang **tidak** berubah adalah shell HTML/JS-nya sendiri: elemen `<model-viewer>` dengan atribut AR-nya, logika `app.js` untuk injeksi hotspot/info panel/kuis/bahasa, tema CSS, dan hosting HTTPS GitHub Pages. Shell-nya ditulis untuk membaca hotspot dari JSON dan model dari satu jalur `src`, jadi menukar aset adalah tugas data dan ekspor, bukan menulis ulang.


### 4.7 Refleksi: apa yang <model-viewer> ambil alih dari saya — dan apa yang tidak


Memakai `<model-viewer>` memindahkan cukup banyak urusan teknis AR dari pundak saya. Komponen ini menangani **siklus hidup sesi WebXR** sendiri — mendeteksi `navigator.xr`, meminta sesi immersive-ar, mengomposit model ke passthrough kamera, melakukan hit-test lantai untuk `ar-placement="floor"`, dan menjaga miniatur tetap terjangkar saat ponsel bergerak. Ia juga menyediakan **serah terima lintas platform** lewat satu atribut: `ar-modes="webxr scene-viewer quick-look"` membiarkan Android jatuh ke Scene Viewer (dan iOS ke Quick Look dengan ekspor USDZ) tanpa saya menulis kode aplikasi khusus platform. Ia mem-parse GLB saya, menerapkan material PBR dengan pencahayaan lingkungan netral (`environment-image="neutral"`, `exposure="0.8"`), memberi kontrol orbit/pinch sentuh untuk tampilan non-AR, dan menyediakan mekanisme slot hotspot (`slot="hotspot-…"`, `data-position`, `data-normal`) dengan fade berbasis normal dan event visibilitas. Merilisnya cukup dengan file statis di GitHub Pages lewat HTTPS — tanpa build native, tanpa server, tanpa plugin.


Yang **tidak** dilakukannya adalah memutuskan apakah pengalamannya sudah benar. Konten edukatif — lima teks dwibahasa dan penempatannya di permukaan — beserta landasan UNESCO-nya adalah milik saya. **Skala dunia nyata** juga milik saya: saya memilih miniatur meja 0.50 m secara sengaja (bukan 47 m yang asli) dan menghitung skala 0.328947 serta `ar-scale="fixed"`; komponennya menghormati angka yang saya berikan tetapi tidak bisa tahu apakah angka itu masuk akal untuk sebuah meja. **Provenance** bukan sesuatu yang bisa dinyatakan runtime: bahwa modelnya berasal dari OBJ Module 3/4 saya sendiri, dikonversi `make_siwa_glb.py`, dan tidak memakai aset unduhan harus dicatat di `hotspots.json`, `README.md`, dan footer aplikasi. **Penempatan hotspot** — posisi di permukaan sesungguhnya dan normal yang mengarah keluar — ditulis tangan; komponennya memudar berdasarkan normal, bukan oklusi geometris, jadi ia tidak memberi tahu apakah sebuah pin secara logis “terhalang” dari rute pengguna mengelilingi model. Yang paling tajam, bug **DOM Overlay WebXR** adalah tugas saya untuk menemukan dan memperbaikinya: `<model-viewer>` memberi saya sesi AR, tetapi info panel saya hidup di luarnya sehingga lenyap di ponsel sampai saya memindahkannya ke dalam viewer. Pembagiannya jelas: `<model-viewer>` mengabstraksi sesi AR, rendering, dan serah terima platform; kebenaran konten, skala, provenance, penempatan hotspot, dan integrasi UI tetap tugas pengembang.


## 5. Batasan dan ancaman terhadap validitas


Karya ini jujur tentang apa yang dibuktikan dan tidak dibuktikannya:


- **Capture Lab 1 lebih sedikit dan lebih sulit daripada yang diminta brief.** 10 foto alih-alih 15–30, backlit, subjek bertekstur rendah, meja putih polos, orientasi portrait/landscape bercampur, dan WhatsApp menghapus EXIF serta memperkecil salinan kerjanya. File original mempertahankan EXIF dan mengonfirmasi kameranya, tetapi tidak dipakai untuk merekonstruksi botolnya. Ray pinhole memakai principal point di tengah, piksel persegi, dan tanpa distorsi lensa; ini estimasi orde pertama, bukan pemecahan kamera terkalibrasi.
- **Rekonstruksi Lab 2 adalah pengganti kecil yang sengaja dibuat untuk NeRF sungguhan.** Ia memakai scene analitik deterministik (diperluas dengan candi samping tiga tingkat saya), render 20×16 px, delapan view, grid voxel 12³ dengan lookup voxel terdekat, tanpa interpolasi trilinear, tanpa positional encoding, tanpa jaringan saraf, dan tanpa warna yang bergantung sudut pandang. Nilai PSNR-nya berguna untuk membandingkan model buggy/fixed dan inisialisasi σ_raw dalam kondisi identik; nilainya tidak sebanding dengan hasil NeRF sungguhan pada foto. Novel view 14.32 dB mencerminkan grid kasarnya sama besarnya dengan keterbatasan view-nya.
- **Tidak ada run nerfstudio / COLMAP / GPU sungguhan.** Host ini tidak punya GPU CUDA atau pipeline capture nyata; pembahasan nerfstudio di Section 1.3 berasal dari membaca dokumentasi Camera Models dan Nerfacto-nya, bukan dari menjalankan `ns-train`. Ekstensi itu tetap menjadi bacaan/latihan opsional.
- **Aset Lab 3 adalah blockout low-poly, bukan pengganti hasil fotogrametri atau AI.** Ia punya 594 segitiga flat-shaded dan empat material, tanpa relief ukiran atau tekstur; konten edukatifnya sengaja umum dan mengutip UNESCO. Skala meja 0.50 m adalah pilihan interaksi yang sengaja untuk diletakkan di meja, bukan representasi skala asli monumen 47 m.
- **Cakupan verifikasi.** `verify_ar_app.py` memeriksa semuanya hingga serah terima WebXR di Chromium headless; sesi AR-nya sendiri diuji di satu perangkat Android fisik (Samsung Galaxy A50, Chrome 159.0.8154.112). Tidak ada uji iOS Quick Look, tidak ada uji beban pencahayaan/tracking multi-perangkat, dan tidak ada pengukuran formal marker drift; tangkapan layarnya adalah bukti jalur yang diuji, bukan jaminan lintas perangkat.
- **Pengecekan provenance masih usulan, belum tersambung ke CI.** Field README dan manifest per-aset dijelaskan di Section 1.4(c); mengimplementasikan skrip lint dan workflow-nya adalah langkah pengerasan berikutnya.


**Yang akan saya lakukan berikutnya.** Mengalibrasi intrinsik dan distorsi lensa A50 dengan papan catur atau memakai pose COLMAP; mengambil 20–30 frame Stevia yang tajam dan bertekstur lalu menjalankan `ns-train nerfacto` milik nerfstudio di mesin GPU untuk dibandingkan dengan pipeline mainan; menambah set hotspot per sisi (atau sistem penanda kecil yang sadar rotasi) untuk menangani oklusi; mengekspor varian USDZ untuk iOS Quick Look; dan menyambungkan lint provenance ke CI.


## 6. Reproduktibilitas dan kesiapan viva (A5)


### 6.1 Transkrip clean-clone


Clone baru dari `https://github.com/Jugeres/Grafkom-Modul-5` dibuat di direktori sementara di Windows dan dijalankan dengan virtual environment baru. Commit kode yang tercatat adalah **`0ca715f`**; semua commit setelahnya di repositori ini hanya mengubah dokumentasi. Perintah clean-clone-nya:


**Listing 2. Urutan perintah clean-clone (Windows PowerShell).**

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


Catatan tentang langkah `python make_temple_glb.py` di brief: skrip itu milik candi prosedural starter dan hanya disimpan sebagai referensi. Aset Lab 3 pada pengumpulan ini dibuat oleh `ar_app/make_siwa_glb.py`, langkah pembuatan aset yang setara untuk model Candi Siwa saya sendiri; clean clone mengonfirmasi bahwa skrip ini membuat ulang `candi_siwa.glb` dan `hotspots.json` identik byte-per-byte dari OBJ yang telah di-commit.


Run clean-clone berhasil di setiap langkah: `CLONE_EXIT=0 COMMIT=0ca715f`; `pip install -q -r requirements.txt` keluar dengan kode 0; `lab1_pinhole.py` mereproduksi ray `(0.1629, −0.1222, −0.9790)`; `make_siwa_glb.py` menulis `candi_siwa.glb` (49.3 KB, 594 segitiga) dan 5 hotspot; `tests.py` mencetak **ALL CHECKS PASSED (17 ok)**; `capture.py` meregenerasi delapan view; `fit_nerf_toy.py` melaporkan PSNR latih 20.43 dB, PSNR novel view 14.32 dB, dan MSE 0.13648 → 0.00963; dan `python -m http.server 8743` menyajikan `index.html` dengan **HTTP 200**, content-length 3409, dan string “Candi Siwa” ada di dalamnya. Transkrip lengkapnya direproduksi di Appendix A dan disimpan di `docs/report_figures/clean_clone_transcript.txt`. Menjalankan `ar_app/verify_ar_app.py` (memerlukan instalasi Playwright opsional) lulus **15/15** pengecekan baik terhadap localhost maupun URL live. Baris “Verified” yang sekarang tercatat di `README.md` adalah:


> **README.md — baris Verified**
>
> Verified (2026-12-29, Windows + Python 3.12.3 + NumPy 2.6.0): fresh clone of https://github.com/Jugeres/Grafkom-Modul-5 (commit 0ca715f) → pip install -r requirements.txt → python lab1_pinhole.py → python ar_app/make_siwa_glb.py → python tests.py ALL CHECKS PASSED (17 ok) → python -m http.server 8743 serves the app (HTTP 200); verify_ar_app.py 15/15 locally and on the live GitHub Pages URL; physical WebXR AR PASSED on a Samsung Galaxy A50 (SM-A505F), Chrome 159.0.8154.112, including hotspot info panel in AR.


### 6.2 URL AR app yang dihosting dan uji perangkat


**Tabel 9. URL deliverable, hosting, dan hasil perangkat fisik.**

| Item | Hasil |
| --- | --- |
| Repositori publik | https://github.com/Jugeres/Grafkom-Modul-5 |
| AR app yang dihosting | https://jugeres.github.io/Grafkom-Modul-5/ar_app/  (root mengalihkan ke `ar_app/`) |
| Kebutuhan hosting | GitHub Pages lewat HTTPS (secure context wajib untuk WebXR AR); `.nojekyll` disertakan |
| Uji perangkat fisik | Samsung Galaxy A50 (`SM-A505F`), Android, Chrome 159.0.8154.112, 29 Des 2026 |
| Yang teramati | Sesi WebXR AR diluncurkan dari “View in your space (AR)”; Candi Siwa 0.50 m diletakkan di meja; 5 hotspot terpasang; setelah perbaikan DOM Overlay, mengetuk hotspot menampilkan info panel di AR |
| File bukti | `docs/evidence/ar_samsung_a50_webxr_tableside.jpg` (tampilan kamera AR), `ar_samsung_a50_webxr_infopanel.jpg` (info panel di AR), `ar_samsung_a50_3d_hotspots.jpg` (tampilan hotspot 3D) |


### 6.3 Walkthrough viva: satu commit, dua pertanyaan kunci


**Commit yang ditelusuri: `4e9ab0e` — “fix(ar): move info panel + quiz banner inside model-viewer for WebXR DOM Overlay”.** Di `ar_app/index.html`, `<aside id="info-panel">` dan `<div id="quiz-banner">` dipindahkan dari elemen sibling di luar `<model-viewer>` ke slot default-nya (elemen yang sama yang menjadi tempat slot `ar-button` dan root DOM Overlay WebXR). `ar_app/style.css` memberi panel-panel itu `pointer-events: auto; z-index: 10` agar tetap bisa diklik di atas model. `ar_app/verify_ar_app.py` mendapat pengecekan regresi yang memastikan kedua node adalah keturunan `viewer.contains(...)` dengan `pointer-events: auto` hasil komputasi. Menelusuri commit ini menceritakan seluruh bug Lab 3: ditemukan di A50, didiagnosis sebagai masalah cakupan DOM Overlay, diperbaiki di dua file, dijaga oleh satu tes, di-deploy ulang, dan diverifikasi ulang di ponsel (Gambar 6).


**Tabel 10. Bank pertanyaan viva dengan jawaban ringkas.**

| Pertanyaan | Jawaban |
| --- | --- |
| Kenapa memakai fungsi aktivasi ini di sini? | Densitas memakai σ = softplus(σ_raw) = ln(1 + e^{σ_raw}) supaya σ selalu positif; α = 1 − e^{−σδ} harus berada di (0, 1), dan σ negatif akan memberi α < 0 (transmitansi > 1, penambahan energi yang tak fisis). softplus halus dan terdiferensiasi, dengan turunan sigmoid(σ_raw). Pada σ_raw = 0 ia mulai dari ln 2 ≈ 0.693 — tidak nol dan gradiennya sehat (0.5); mulai dari −5 menghimpit gradien dengan faktor sigmoid(−5) ≈ 0.0067 (§12.1). Warna memakai c = sigmoid(c_raw) agar tetap di (0, 1) dengan turunan c(1 − c), maksimal di c = 0.5 (abu-abu netral). Keduanya membiarkan variabel optimasi bebas sementara kendala fisisnya ditegakkan lewat squashing terdiferensiasi yang tetap. |
| Apa yang terjadi kalau model ini punya lubang yang tembus oleh ray sampai ujung? | Volume rendering tidak butuh kasus khusus: sampel di dalam lubang punya σ ≈ 0, jadi α ≈ 0, bobot ≈ 0, dan transmitansi lewat tanpa berubah. Warna akhirnya C = Σ T_i α_i c_i + T_N c_bg; jika raynya keluar tanpa mengenai densitas, T_N ≈ 1 dan pikselnya pada dasarnya berwarna background. Berbeda dengan z-buffer, tidak ada uji “kena”. Jika lubangnya terbatas, sampel di dinding dalam yang jauh tetap berkontribusi setelah lubang sesuai sisa transmitansinya. Pada grid yang dipelajari, lubang hanya terekonstruksi benar jika ada view latih yang melihat menembusnya; kalau tidak, grid bisa menghalusinasi densitas/floaters di situ — karena itulah cakupan view penting. |
| Kenapa PSNR view latih saja bukan bukti yang cukup? | Itu mengukur kecocokan pada view yang sudah dilihat optimiser (optimasi), bukan generalisasi ke view baru. Grid 2-view yang buggy malah skornya lebih tinggi di view latih (20.81 dB vs 19.30 dB) tetapi hanya 9.34 dB vs 11.99 dB di view held-out 190°, karena dua view yang terpisah 20° kurang membatasi scene 3D-nya. Hanya view yang benar-benar held-out yang bisa mengungkap kegagalannya. |
| Dari mana kamu tahu gradien yang diturunkan manual itu benar tanpa autograd? | tests.py membandingkannya dengan central finite difference dari renderer forward yang sesungguhnya (ε = 1e-4) pada voxel acak: max\|err\| = 4.89e-11 terhadap ambang 1e-6. Menghapus suku suffix/background dengan sengaja membuat pengecekan yang sama gagal dengan max\|err\| = 1.91e-01, membuktikan tesnya mendeteksi kesalahan nyata, bukan lulus karena konstruksi. |
| Kenapa voxel terdekat dan bukan trilinear? Apa yang akan berubah dengan trilinear? | Lookup voxel terdekat membuat backward pass-nya berupa scatter-add sederhana yang bisa diturunkan dan diverifikasi manual; itulah juga sebab grid 12³ kita terlihat kotak-kotak. Interpolasi trilinear akan mendistribusikan gradien tiap sampel ke 8 voxel tetangga dan mencampur densitas/warnanya, menghasilkan render yang lebih halus dengan konsekuensi aturan rantai yang lebih rumit. NeRF/Instant-NGP sungguhan memakai fitur trilinear/hash-grid, MLP, dan positional encoding. |
| Kenapa eksperimennya memakai sigma_raw = 0 sebagai default? | Itu titik netral softplus: σ = ln 2 > 0 dengan faktor gradien sigmoid(0) = 0.5. Eksperimen pitfall menunjukkan σ_raw = −5 berakhir di MSE 0.05917 versus 0.01697 untuk 0.0 dengan pengaturan identik — gradien yang terhimpit membuat pembelajaran macet. |
| Kenapa AR membutuhkan HTTPS? | WebXR dan sensor kamera/perangkat membutuhkan secure context. GitHub Pages menyajikan aplikasinya lewat HTTPS, sehingga A50 bisa meluncurkan WebXR AR; HTTP polos di IP LAN bisa gagal diam-diam memulai AR di Android. |


### 6.4 Perintah cepat untuk sesi tanya-jawab langsung


**Listing 3. Perintah viva langsung (dari root repo).**

```text
.venv\Scripts\python.exe tests.py                 # -> ALL CHECKS PASSED (17 ok)
.venv\Scripts\python.exe break_gradient_demo.py  # -> max|err| = 1.91e-01 (fails as intended)
.venv\Scripts\python.exe nerf_bug.py             # -> buggy 9.34 dB vs fixed 11.99 dB (+2.65 dB)
.venv\Scripts\python.exe experiment_pitfalls.py  # -> -5.0: 0.05917 vs 0.0: 0.01697
.venv\Scripts\python.exe ar_app\verify_ar_app.py http://localhost:8743   # local server first
# open https://jugeres.github.io/Grafkom-Modul-5/ar_app/ on the A50 -> View in your space (AR)
```


---


## Appendix A. Transkrip lengkap clean-clone


Diambil di Windows PowerShell pada 29 Desember 2026 dari clone baru commit `0ca715f`. Catatan: perintah yang dipakai untuk membangun model Lab 3 adalah `ar_app/make_siwa_glb.py`, pengganti kami untuk `make_temple_glb.py` milik starter. Keluaran perintah di bawah ini dibiarkan dalam bahasa aslinya (Inggris).


**Transkrip clean-clone (`docs/report_figures/clean_clone_transcript.txt`).**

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


## Appendix B. Referensi dan sumber


1. [Module 5 brief] “Module 5: AI Graphics — NeRF, World Models & AR”, Computer Graphics Practicum, S1 Informatika, Universitas Muhammadiyah Surabaya, `Module5_EN.pdf`, pp. 24–28 (Lab Activities 1–3, Analysis Assignment A1–A5).
2. nerfstudio, “Camera Models” (Perspective, Fisheye, Equirectangular, Distortion Parameters: [k1, k2, k3, k4] and [p1, p2]), https://docs.nerf.studio/nerfology/model_components/visualize_cameras.html (accessed 29 Dec 2026).
3. nerfstudio, “Nerfacto” (pose refinement, per-image appearance conditioning, proposal sampling, scene contraction, hash encoding), https://docs.nerf.studio/nerfology/methods/nerfacto.html (accessed 29 Dec 2026).
4. Ted Litchfield, “ArtStation will allow artists to opt out of AI programs using their creations, but concerns remain”, PC Gamer, 17 December 2022, https://www.pcgamer.com/artstation-will-allow-artists-to-opt-out-of-ai-programs-using-their-creations-but-concerns-remain/ (accessed 29 Dec 2026).
5. Claire Voon, “Could the Nefertiti Scan Be a Hoax — and Does that Matter?”, Hyperallergic, 9 March 2016, https://hyperallergic.com/could-the-nefertiti-scan-be-a-hoax-and-does-that-matter/ (accessed 29 Dec 2026).
6. Staatliche Museen zu Berlin, “Response to the Alleged ‘Nefertiti Hack’ at the Neues Museum”, 9 March 2016, https://www.smb.museum/en/whats-new/detail/response-to-the-alleged-nefertiti-hack-at-the-neues-museum/ (accessed 29 Dec 2026).
7. UNESCO World Heritage Centre, “Prambanan Temple Compounds”, https://whc.unesco.org/en/list/642/ (educational source cited in hotspots.json; accessed 29 Dec 2026).
8. Google, “Annotations” (`<model-viewer>` hotspots: `slot="hotspot-…"`, `data-position`, `data-normal`, visibility/opacity), https://modelviewer.dev/examples/annotations/index.html (accessed 29 Dec 2026).
9. Project repository: https://github.com/Jugeres/Grafkom-Modul-5 — files `README.md`, `lab1_pinhole.py`, `ray_generator.py`, `volume_render.py`, `nerf_toy.py`, `capture.py`, `fit_nerf_toy.py`, `nerf_bug.py`, `break_gradient_demo.py`, `experiment_pitfalls.py`, `tests.py`, `ar_app/make_siwa_glb.py`, `ar_app/index.html`, `ar_app/app.js`, `ar_app/style.css`, `ar_app/verify_ar_app.py`.
