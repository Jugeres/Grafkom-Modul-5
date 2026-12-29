"""Lab 1 -- capture manifest + by-hand pinhole ray for the student's phone.

Input: 10 WhatsApp photos of a 15 ml Stevia bottle in
`data/lab1_stevia_capture/` (taken with a Samsung Galaxy A50).

Why the focal-length estimate is an estimate:
    WhatsApp strips EXIF metadata when images are forwarded, so `FocalLength`
    and `FocalLengthIn35mmFilm` are absent from these JPEGs. We therefore use
    the Samsung Galaxy A50 main-camera specification (26 mm, 35mm-equivalent)
    and the 4:3 image diagonal to estimate f in pixels -- the method suggested
    by Module 5 Lab 1 ("sensor spec + image width").

# TODO VERIFIKASI: confirm 26 mm equivalent + original EXIF on the phone's
# gallery copy if available before submission.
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

# Samsung Galaxy A50 (SM-A505F) main rear camera: 25 MP, f/1.7, 26 mm
# (35mm-equivalent, diagonal). TODO VERIFIKASI against the original photo EXIF.
FOCAL_35MM_EQUIV_MM = 26.0
FULL_FRAME_DIAGONAL_MM = 43.266615305567875  # sqrt(36^2 + 24^2)

# One chosen pixel on the front-view portrait photo (stevia_02.jpeg, 1200x1600):
# sits on the right side of the bottle label. Pixel origin top-left, v down.
CHOSEN_IMAGE = "stevia_02.jpeg"
CHOSEN_PIXEL = (800.0, 950.0)


def inspect_images():
    entries = []
    for path in sorted(glob(os.path.join(CAPTURE_DIR, "*.jpeg"))):
        im = Image.open(path)
        exif = im.getexif()
        entries.append({
            "file": os.path.basename(path),
            "width": im.width,
            "height": im.height,
            "orientation": "portrait" if im.height >= im.width else "landscape",
            "exif_tags": len(exif),
        })
    return entries


def main():
    entries = inspect_images()
    print(f"Lab 1 capture: {len(entries)} photos in {CAPTURE_DIR}")
    for e in entries:
        print(f"  {e['file']}  {e['width']}x{e['height']}  {e['orientation']}  exif_tags={e['exif_tags']}")

    chosen = next(e for e in entries if e["file"] == CHOSEN_IMAGE)
    w, h = chosen["width"], chosen["height"]
    diagonal_px = float(np.hypot(w, h))
    # 35mm-equivalent focal length is defined on the full-frame diagonal.
    f_px = FOCAL_35MM_EQUIV_MM / FULL_FRAME_DIAGONAL_MM * diagonal_px
    cx, cy = w / 2.0, h / 2.0
    u, v = CHOSEN_PIXEL

    dir_cam = pixel_to_camera_dir(u, v, f_px, f_px, cx, cy)
    norm_dir = dir_cam / np.linalg.norm(dir_cam)

    print("\nSamsung Galaxy A50 pinhole estimate")
    print(f"  image = {CHOSEN_IMAGE} ({w}x{h}), diagonal = {diagonal_px:.1f} px")
    print(f"  f_35mm_equiv = {FOCAL_35MM_EQUIV_MM:.1f} mm  # TODO VERIFIKASI EXIF asli")
    print(f"  f_px = {f_px:.2f} px, principal point = ({cx:.1f}, {cy:.1f})")
    print(f"  pixel (u,v) = ({u:.0f}, {v:.0f})")
    print(f"  unnormalised camera-space direction = ({dir_cam[0]:.4f}, {dir_cam[1]:.4f}, {dir_cam[2]:.4f})")
    print(f"  normalised direction                = ({norm_dir[0]:.4f}, {norm_dir[1]:.4f}, {norm_dir[2]:.4f})")
    print(f"  ||normalised|| = {np.linalg.norm(norm_dir):.6f}")

    manifest = {
        "device": "Samsung Galaxy A50 (SM-A505F)",
        "note": "10 photos only: backlit room lighting; 9 portrait + 1 landscape; "
                "white desk background; WhatsApp stripped EXIF.",
        "capture_count": len(entries),
        "images": entries,
        "camera_estimate": {
            "focal_35mm_equiv_mm": FOCAL_35MM_EQUIV_MM,
            "full_frame_diagonal_mm": FULL_FRAME_DIAGONAL_MM,
            "focal_px": round(float(f_px), 4),
            "principal_point": [cx, cy],
            "_todo": "TODO VERIFIKASI 26 mm equivalent against original EXIF on phone",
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
