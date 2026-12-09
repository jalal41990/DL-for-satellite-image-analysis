"""User-friendly Python interface to the 6SV atmospheric model."""

from .correct import sixs_correct, sixs_forward
from .runner import SixSVConfig, run_sixsv

__all__ = [
    "SixSVConfig",
    "run_sixsv",
    "sixs_correct",
    "sixs_forward",
    "__version__",
]

__version__ = "0.1.0"
