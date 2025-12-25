from typing import Tuple
import numpy as np

# Placeholder data I/O utilities. Replace with real dataset readers.


def load_optical_patch(lat: float, lon: float, patch_size_px: int = 128) -> np.ndarray:
    """
    Load/crop an optical albedo patch for the given lat/lon.
    This is a stub that returns a synthetic gradient patch.
    """
    # Synthetic gradient as placeholder
    y = np.linspace(0, 1, patch_size_px, dtype=np.float32)
    x = np.linspace(0, 1, patch_size_px, dtype=np.float32)
    grid = np.outer(y, x)
    patch = grid[None, ...]  # 1xHxW
    return patch


def load_sparse_xrf(lat: float, lon: float, patch_size_px: int = 128) -> np.ndarray:
    """
    Load sparse XRF line intensities (Mg, Al, Si) aligned to the patch grid.
    This stub creates low-frequency synthetic signals as placeholders.
    """
    yy = np.linspace(0, np.pi, patch_size_px, dtype=np.float32)
    xx = np.linspace(0, np.pi, patch_size_px, dtype=np.float32)
    Y, X = np.meshgrid(yy, xx, indexing="ij")
    mg = (np.sin(X) * np.cos(Y)) * 0.5 + 0.5
    al = (np.cos(X * 0.5) * np.sin(Y * 0.7)) * 0.5 + 0.5
    si = (np.sin(X * 0.3 + Y * 0.2)) * 0.5 + 0.5
    xrf = np.stack([mg, al, si], axis=0)  # 3xHxW
    return xrf.astype(np.float32)


def load_confidence_weights(lat: float, lon: float, patch_size_px: int = 128) -> np.ndarray:
    """
    Return weights map; higher weights near center to mimic high-confidence flare region.
    """
    Y, X = np.mgrid[0:patch_size_px, 0:patch_size_px].astype(np.float32)
    cy, cx = patch_size_px / 2, patch_size_px / 2
    dist = np.sqrt((Y - cy) ** 2 + (X - cx) ** 2)
    sigma = patch_size_px / 4
    weights = np.exp(-(dist ** 2) / (2 * sigma ** 2))
    # Normalize to [0.2, 1.0]
    weights = 0.2 + 0.8 * (weights - weights.min()) / (weights.max() - weights.min() + 1e-6)
    return weights.astype(np.float32)
