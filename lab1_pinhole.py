"""Lab 1 -- capture manifest + by-hand pinhole ray for the student's phone.

Two photo sets of the same 15 ml Stevia bottle capture exist in the repo:

* `data/lab1_stevia_capture/` -- the 10 photos forwarded over WhatsApp, resized
  to 1200x1600 / 1600x1200 and with all EXIF metadata stripped (`exif_tags=0`).
  These are the compact working set used for the by-hand ray below.
* `data/lab1_stevia_original/` -- the 11 original 4032x3024 camera JPEGs from
  the Samsung Galaxy A50 (SM-A505F), with full EXIF intact:
  FocalLength = 3.93 mm, FocalLengthIn35mmFilm = 26 mm, Orientation 3/6/8.
  This CONFIRMS the 26 mm-equivalent assumption used previously.

Pinhole estimate: on the 4:3 frame, a 35mm-equivalent focal length is defined
on the full-frame diagonal (sqrt(36^2 + 24^2) = 43.2666 mm), so
f_px = (f_35mm_eq / 43.2666) * image_diagonal_px.
"""
from __future__ import annotations

import json
import os
from glob import glob

import numpy as np
from PIL import Image, ExifTags

from ray_generator import pixel_to_camera_dir

HERE = os.path.dirname(os.path.abspath(__file__))
CAPTURE_DIR = os.path.join(HERE, "data", "lab1_stevia_capture")
ORIGINAL_DIR = os.path.join(HERE, "data", "lab1_stevia_original")

# Verified from the original camera JPEG EXIF (data/lab1_stevia_original/*.jpg):
#   Make=samsung, Model=SM-A505F, FocalLength=3.93 mm,
#   FocalLengthIn35mmFilm=26 mm (all 11 originals agree).
FOCAL_35MM_EQUIV_MM = 26.0
FULL_FRAME_DIAGONAL_MM = 43.266615305567875  # sqrt(36^2 + 24^2)

# One chosen pixel on the front-view portrait photo (stevia_02.jpeg, 1200x1600):
# sits on the right side of the bottle label. Pixel origin top-left, v down.
CHOSEN_IMAGE = "stevia_02.jpeg"
CHOSEN_PIXEL = (800.0, 950.0)


def _orientation(w, h):
    return "portrait" if h >= w else "landscape"


def inspect_images(directory, pattern):
    entries = []
    for path in sorted(glob(os.path.join(directory, pattern))):
        im = Image.open(path)
        exif = im.getexif()
        ifd = exif.get_ifd(0x8769) if exif else {}
        tags = {ExifTags.TAGS.get(k, k): v for k, v in list(exif.items()) + list(ifd.items())}
        def _num(v):
            try:
                return round(float(v), 2)
            except (TypeError, ValueError):
                return v

        entries.append({
            "file": os.path.basename(path),
            "width": im.width,
            "height": im.height,
            "orientation": _orientation(im.width, im.height),
            "exif_tags": len(exif),
            "make": tags.get("Make"),
            "model": tags.get("Model"),
            "focal_length_mm": _num(tags.get("FocalLength")),
            "focal_35mm_equiv_mm": _num(tags.get("FocalLengthIn35mmFilm")),
            "exif_orientation": _num(tags.get("Orientation")),
        })
    return entries


def main():
    entries = inspect_images(CAPTURE_DIR, "*.jpeg")
    originals = inspect_images(ORIGINAL_DIR, "*.jpg")
    print(f"Lab 1 capture (WhatsApp, EXIF stripped): {len(entries)} photos in {CAPTURE_DIR}")
    for e in entries:
        print(f"  {e['file']}  {e['width']}x{e['height']}  {e['orientation']}  exif_tags={e['exif_tags']}")

    print(f"\nLab 1 originals (full EXIF): {len(originals)} photos in {ORIGINAL_DIR}")
    for e in originals:
        print(f"  {e['file']}  {e['width']}x{e['height']}  orient_tag={e['exif_orientation']}  "
              f"{e['make']} {e['model']}  f={e['focal_length_mm']} mm "
              f"({e['focal_35mm_equiv_mm']} mm eq)")

    exif_f35 = sorted({e["focal_35mm_equiv_mm"] for e in originals})
    exif_model = sorted({e["model"] for e in originals})
    exif_fl = sorted({e["focal_length_mm"] for e in originals})
    assert exif_f35 == [FOCAL_35MM_EQUIV_MM], f"unexpected EXIF 35mm eq: {exif_f35}"
    assert exif_model == ["SM-A505F"], f"unexpected EXIF model: {exif_model}"

    chosen = next(e for e in entries if e["file"] == CHOSEN_IMAGE)
    w, h = chosen["width"], chosen["height"]
    diagonal_px = float(np.hypot(w, h))
    # 35mm-equivalent focal length is defined on the full-frame diagonal.
    f_px = FOCAL_35MM_EQUIV_MM / FULL_FRAME_DIAGONAL_MM * diagonal_px
    cx, cy = w / 2.0, h / 2.0
    u, v = CHOSEN_PIXEL

    dir_cam = pixel_to_camera_dir(u, v, f_px, f_px, cx, cy)
    norm_dir = dir_cam / np.linalg.norm(dir_cam)

    # Same calculation on an original 4032x3024 camera frame (4:3 diagonal
    # 5040 px) for the A1 report.
    ow, oh = originals[0]["width"], originals[0]["height"]
    orig_diag = float(np.hypot(ow, oh))
    orig_f_px = FOCAL_35MM_EQUIV_MM / FULL_FRAME_DIAGONAL_MM * orig_diag

    print("\nSamsung Galaxy A50 pinhole estimate (EXIF-verified)")
    print(f"  device = {exif_model[0]}, native FocalLength = {exif_fl[0]} mm, "
          f"FocalLengthIn35mmFilm = {exif_f35[0]} mm")
    print(f"  image = {CHOSEN_IMAGE} ({w}x{h}), diagonal = {diagonal_px:.1f} px")
    print(f"  f_px = {f_px:.2f} px, principal point = ({cx:.1f}, {cy:.1f})")
    print(f"  original frame {ow}x{oh}: diagonal = {orig_diag:.1f} px, f_px = {orig_f_px:.2f} px")
    print(f"  pixel (u,v) = ({u:.0f}, {v:.0f})")
    print(f"  unnormalised camera-space direction = ({dir_cam[0]:.4f}, {dir_cam[1]:.4f}, {dir_cam[2]:.4f})")
    print(f"  normalised direction                = ({norm_dir[0]:.4f}, {norm_dir[1]:.4f}, {norm_dir[2]:.4f})")
    print(f"  ||normalised|| = {np.linalg.norm(norm_dir):.6f}")

    manifest = {
        "device": "Samsung Galaxy A50 (SM-A505F)",
        "note": "10 WhatsApp photos (6 portrait, 4 landscape; EXIF stripped by WhatsApp); "
                "backlit room lighting, white desk background. 11 full-resolution originals "
                "(4032x3024, EXIF intact) kept in data/lab1_stevia_original/.",
        "capture_count": len(entries),
        "images": entries,
        "originals_count": len(originals),
        "originals_exif": {
            "verified": True,
            "make": originals[0]["make"],
            "model": exif_model[0],
            "focal_length_mm": exif_fl[0],
            "focal_35mm_equiv_mm": exif_f35[0],
            "width": ow,
            "height": oh,
            "files": originals,
        },
        "camera": {
            "focal_35mm_equiv_mm": FOCAL_35MM_EQUIV_MM,
            "full_frame_diagonal_mm": FULL_FRAME_DIAGONAL_MM,
            "focal_px": round(float(f_px), 4),
            "principal_point": [cx, cy],
            "original_focal_px": round(float(orig_f_px), 4),
            "verified_from_exif": True,
        },
        "by_hand_ray": {
            "image": CHOSEN_IMAGE,
            "pixel_uv": list(CHOSEN_PIXEL),
            "unnormalised_camera_dir": [float(x) for x in dir_cam],
            "normalised_camera_dir": [float(x) for x in norm_dir],
        },
    }
    out_path = os.path.join(CAPTURE_DIR, "capture_manifest.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"\nwrote {out_path}")


if __name__ == "__main__":
    main()
