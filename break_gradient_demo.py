"""Lab 2 -- 'break it on purpose' check for the hand-derived gradient.

Drops the suffix/background term from the backward pass (i.e. pretends
raising alpha_k does NOT block anything behind it) and runs the same central
finite-difference comparison as tests.py. The check must fail loudly:
proving the finite-difference test has teeth rather than passing by
construction.
"""
from __future__ import annotations

import numpy as np

from nerf_toy import VoxelGrid, VoxelGrid as Grid, render_grid, ring_camera


def backward_grid_without_suffix(grid: VoxelGrid, cache, d_image):
    """Deliberately BROKEN backward pass: omits the suffix + background term."""
    alpha = cache["alpha"]
    color = cache["color"]
    weights = cache["weights"]
    delta = cache["delta"]
    sigma_raw = cache["sigma_raw"]
    flat_idx = cache["flat_idx"]

    T = weights / np.clip(alpha, 1e-8, None)
    d_color = weights[..., None] * d_image[..., None, :]
    d_alpha_direct = T * (color * d_image[..., None, :]).sum(axis=-1)
    # BUG: instead of subtracting (suffix + bg_dot) / (1 - alpha), keep only
    # the direct term -- as if a sample's opacity did not block later samples.
    d_alpha = d_alpha_direct

    d_sigma = d_alpha * delta * (1.0 - alpha)
    d_sigma_raw = d_sigma * Grid._sigmoid(sigma_raw)
    d_color_raw = d_color * color * (1.0 - color)
    grid.accumulate(flat_idx.reshape(-1), d_sigma_raw.reshape(-1), d_color_raw.reshape(-1, 3))


def main():
    grid = VoxelGrid(resolution=4, seed=1)
    rng = np.random.default_rng(2)
    grid.sigma_raw = rng.normal(0, 1, size=grid.sigma_raw.shape)
    grid.color_raw = rng.normal(0, 1, size=grid.color_raw.shape)

    W, H, FOV = 4, 3, 50.0
    cam_pos, c2w = ring_camera(30.0, radius=3.0, height=1.0)
    target = np.random.default_rng(4).uniform(0, 1, size=(H, W, 3))

    def loss_and_render():
        image, cache = render_grid(grid, W, H, FOV, cam_pos, c2w, near=1.0, far=5.0, n_samples=8)
        return float(np.sum((image - target) ** 2)), image, cache

    _, image0, cache = loss_and_render()
    d_image = 2.0 * (image0 - target)
    grid.zero_grad()
    backward_grid_without_suffix(grid, cache, d_image)
    analytic_sigma_grad = grid.sigma_grad.copy()
    analytic_color_grad = grid.color_grad.copy()

    eps = 1e-4
    max_err = 0.0
    rng2 = np.random.default_rng(5)
    probe_idxs = [tuple(rng2.integers(0, 4, size=3)) for _ in range(6)]

    for idx in probe_idxs:
        orig = grid.sigma_raw[idx]
        grid.sigma_raw[idx] = orig + eps
        lp, _, _ = loss_and_render()
        grid.sigma_raw[idx] = orig - eps
        lm, _, _ = loss_and_render()
        grid.sigma_raw[idx] = orig
        numeric = (lp - lm) / (2 * eps)
        max_err = max(max_err, abs(numeric - analytic_sigma_grad[idx]))

    for idx in probe_idxs:
        for ch in range(3):
            full_idx = idx + (ch,)
            orig = grid.color_raw[full_idx]
            grid.color_raw[full_idx] = orig + eps
            lp, _, _ = loss_and_render()
            grid.color_raw[full_idx] = orig - eps
            lm, _, _ = loss_and_render()
            grid.color_raw[full_idx] = orig
            numeric = (lp - lm) / (2 * eps)
            max_err = max(max_err, abs(numeric - analytic_color_grad[full_idx]))

    passed = max_err < 1e-6
    print(f"[{'ok expected pass' if passed else 'FAIL (as intended)'}] broken backward (no suffix term): "
          f"max|err| = {max_err:.2e}  (threshold 1e-6)")
    assert not passed, "broken gradient unexpectedly passed -- test would have no teeth!"
    print("TEST HAS TEETH: dropping the suffix term makes finite differences fail loudly.")


if __name__ == "__main__":
    main()
