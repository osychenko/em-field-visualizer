"""Validated settings for the independent synthetic detector experiment."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DetectorConfig:
    trials: int = 32768
    seed: int = 2026
    workers: int = 1

    def __post_init__(self):
        for name, low, high in (
            ("trials", 2, 1_000_000),
            ("seed", 0, 2**32-1),
            ("workers", 1, 8),
        ):
            value = getattr(self, name)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"{name} must be an integer between {low} and {high}")
