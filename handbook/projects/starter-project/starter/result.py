from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    """What every job returns."""
    done: int = 0
    failed: int = 0
