"""6S-style atmospheric correction helpers (pure Python)."""

from __future__ import annotations

import numpy as np


def sixs_correct(L, xa: float, xb: float, xc: float):
    """Convert at-sensor radiance to surface reflectance using 6S coefficients.

    Formula used by 6SV / Py6S atmospheric-correction mode::

        y = xa * L - xb
        rho = y / (1.0 + xc * y)
    """
    L = np.asarray(L, dtype=float)
    y = xa * L - xb
    return y / (1.0 + xc * y)


def sixs_forward(rho, xa: float, xb: float, xc: float):
    """Invert correction: surface reflectance -> at-sensor radiance."""
    rho = np.asarray(rho, dtype=float)
    y = rho / (1.0 - xc * rho)
    return (y + xb) / xa
