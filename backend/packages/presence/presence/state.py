"""The desktop companion's behaviour, with no window toolkit in it.

`scripts/companion.py` draws a small sprite that floats over the desktop; this
module decides what it should be doing at any moment: which mood it is in, when
it blinks, how far it drifts and where it wanders next. Keeping that arithmetic
here means the sprite's behaviour is tested without opening a window.

Nothing here talks to the API or to Windows; it is arithmetic and a random
number generator, which is all a test needs.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Final

__all__ = [
    "LABELS",
    "MOODS",
    "Frame",
    "Presence",
    "approach",
    "wander_target",
]

MOODS: Final[tuple[str, ...]] = (
    "asleep",
    "idle",
    "listening",
    "thinking",
    "speaking",
    "sorry",
)

# Words as well as a face, as Section 14.11 of idea.md requires: the window
# always draws one of these under the sprite, so a glance never depends on art.
LABELS: Final[dict[str, str]] = {
    "asleep": "asleep",
    "idle": "here",
    "listening": "listening",
    "thinking": "thinking",
    "speaking": "speaking",
    "sorry": "API not reachable",
}

# How far the sprite floats, and the seconds one breath takes, per mood.
_BOB: Final[dict[str, tuple[float, float]]] = {
    "asleep": (2.0, 5.0),
    "idle": (4.0, 4.0),
    "listening": (3.0, 2.5),
    "thinking": (2.5, 1.5),
    "speaking": (5.0, 2.0),
    "sorry": (0.0, 4.0),
}

BLINK_SECONDS: Final = 0.16
BLINK_EVERY: Final = (3.5, 7.0)


@dataclass(frozen=True)
class Frame:
    """One drawn moment: how far to float, how shut the eyes are, and the words."""

    bob: float
    blink: float
    mood: str
    label: str


@dataclass
class Presence:
    """The sprite's clock. `tick` advances it and says what to draw."""

    mood: str = "idle"
    clock: float = 0.0
    blink_end: float = 0.0
    next_blink: float = math.inf
    rng: random.Random = field(default_factory=random.Random, repr=False)

    def __post_init__(self) -> None:
        if self.mood == "":
            self.set_mood("idle")
        else:
            self.set_mood(self.mood)

    def set_mood(self, mood: str) -> None:
        """Switch mood; an unknown name is a programming error, not a silent default."""
        if mood not in MOODS:
            raise ValueError(f"unknown mood {mood!r}; use one of {', '.join(MOODS)}")
        self.mood = mood
        if mood == "asleep":
            self.clock = 0.0
            self.next_blink = math.inf
            self.blink_end = 0.0
        else:
            self.clock = 0.0
            self._schedule_blink()

    def tick(self, dt: float) -> Frame:
        """Advance `dt` seconds and return the frame to draw."""
        if dt <= 0:
            raise ValueError("dt must be positive")
        self.clock += dt
        if self.clock >= self.next_blink:
            self.blink_end = self.clock + BLINK_SECONDS
            self._schedule_blink()
        amplitude, period = _BOB[self.mood]
        bob = amplitude * math.sin(2 * math.pi * self.clock / period)
        return Frame(
            bob=round(bob, 3),
            blink=self._blink(),
            mood=self.mood,
            label=LABELS[self.mood],
        )

    def _schedule_blink(self) -> None:
        if self.mood == "asleep":
            self.next_blink = math.inf
        else:
            self.next_blink = self.clock + self.rng.uniform(*BLINK_EVERY)

    def _blink(self) -> float:
        """0 for open, 1 for shut, with the lid closing and opening over 160 ms."""
        if self.mood == "asleep":
            return 1.0
        if self.next_blink == math.inf:
            return 0.0
        remaining = self.blink_end - self.clock
        if remaining <= 0 or remaining > BLINK_SECONDS:
            return 0.0
        return math.sin(math.pi * (1 - remaining / BLINK_SECONDS))

    def sleeping(self) -> bool:
        """True while the sprite is asleep; used by the tests only."""
        return self.mood == "asleep"


def wander_target(
    x: int,
    y: int,
    width: int,
    height: int,
    screen: tuple[int, int],
    rng: random.Random,
) -> tuple[int, int]:
    """A nearby spot to drift to, always with the whole sprite on the screen."""
    span_x = max(1, min(240, screen[0] - width))
    span_y = max(1, min(160, screen[1] - height))
    target_x = x + rng.randint(-span_x, span_x)
    target_y = y + rng.randint(-span_y, span_y)
    return (
        max(0, min(screen[0] - width, target_x)),
        max(0, min(screen[1] - height, target_y)),
    )


def approach(current: tuple[int, int], target: tuple[int, int], step: int) -> tuple[int, int]:
    """Move `step` pixels towards `target`, stopping exactly on it."""
    if step <= 0:
        raise ValueError("step must be positive")
    dx = target[0] - current[0]
    dy = target[1] - current[1]
    distance = math.hypot(dx, dy)
    if distance <= step:
        return target
    return (
        round(current[0] + dx / distance * step),
        round(current[1] + dy / distance * step),
    )
