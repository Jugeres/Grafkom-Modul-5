"""Lab 2 -- pitfall experiment: crushed gradient from too-negative sigma_raw.

Trains the same 12^3 voxel grid on the 8-view ring capture with different
initial sigma_raw values (-5, -2, 0, +2) and plots training MSE vs iteration.
Softplus'(x) = sigmoid(x): at x = -5 that factor is ~0.0067, so the density
gradient is crushed from step 0 and training stalls (Module 5 section 12.1).
Writes out/pitfall_sigma_init.png and prints the summary table.
"""
from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from nerf_toy import VoxelGrid, render_analytic, ring_camera, train

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out")

W, H, FOV = 20, 16, 50.0
NEAR, FAR, N_SAMPLES = 1.0, 5.0, 32
RADIUS, CAM_HEIGHT = 3.0, 1.0
ANGLES = [0, 45, 90, 135, 180, 225, 270, 315]
RESOLUTION = 12
LR = 100.0
N_ITERS = 300
LOG_EVERY = 10
INIT_VALUES = [-5.0, -2.0, 0.0, 2.0]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    views = [ring_camera(a, radius=RADIUS, height=CAM_HEIGHT) for a in ANGLES]
    targets = [render_analytic(W, H, FOV, cam, c2w, NEAR, FAR, N_SAMPLES) for cam, c2w in views]

    plt.figure(figsize=(8, 5))
    print(f"Pitfall experiment: 12^3 voxel grid, 8 views, lr={LR}, {N_ITERS} iterations")
    for init in INIT_VALUES:
        grid = VoxelGrid(resolution=RESOLUTION, seed=0)
        grid.sigma_raw.fill(init)
        history = train(grid, views, W, H, FOV, targets, NEAR, FAR, N_SAMPLES,
                        lr=LR, n_iters=N_ITERS, log_every=LOG_EVERY)
        iters = [it for it, _ in history]
        mses = [mse for _, mse in history]
        print(f"  sigma_raw init={init:+.1f}: MSE iter 0 = {mses[0]:.5f} -> final = {mses[-1]:.5f}")
        plt.plot(iters, mses, marker="o", markersize=3, label=f"sigma_raw init = {init:+.1f}")

    plt.xlabel("Iteration")
    plt.ylabel("Training MSE")
    plt.title("Pitfall 12.1: crushed gradient from too-negative sigma_raw init")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "pitfall_sigma_init.png")
    plt.savefig(out_path, dpi=150)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
