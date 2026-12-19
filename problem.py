"""Input contract for the supplied normalised data. No third-party dependencies."""
from dataclasses import dataclass
from pathlib import Path
import json

@dataclass(frozen=True)
class Instance:
    capacities: tuple[int, ...]
    W: int = 100
    L: int = 3

    def __post_init__(self):
        if type(self.W) is not int or self.W <= 0:
            raise ValueError("W must be a positive integer")
        if type(self.L) is not int or self.L < 0:
            raise ValueError("L must be a nonnegative integer")
        if not self.capacities or any(type(c) is not int or not 0 <= c <= self.W for c in self.capacities):
            raise ValueError("capacities must be a nonempty integer sequence in [0,W]")

def load_instance(path: str | Path) -> Instance:
    data = json.loads(Path(path).read_text())
    p = data["parameters"]
    c = data["input"]["capacities"]
    if data["indexing"] != "zero-based" or type(c) is not list:
        raise ValueError("expected zero-based numeric capacity list")
    if type(data["input"]["number_of_houses"]) is not int or len(c) != data["input"]["number_of_houses"]:
        raise ValueError("declared item count mismatch")
    # This implementation deliberately supports the normalised index-time model only.
    if p["travel_speed_miles_per_hour"] != 1200 or p["distance_between_successive_houses_miles"] != 10:
        raise ValueError("unsupported distance/speed; index-time model requires 10 miles and 1200 mph")
    return Instance(tuple(c), p["max_group_capacity"], p["fixed_preparation_time_minutes"])
