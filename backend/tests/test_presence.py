from __future__ import annotations

import random

import pytest

from presence import LABELS, MOODS, Presence, approach, wander_target


def test_a_frame_names_the_mood_in_words() -> None:
    frame = Presence().tick(0.05)

    assert frame.mood == "idle"
    assert frame.label == LABELS["idle"]
    assert set(LABELS) == set(MOODS)


def test_the_sprite_blinks_and_opens_again() -> None:
    presence = Presence(rng=random.Random(1))
    blinks = [presence.tick(0.05).blink for _ in range(600)]

    assert max(blinks) > 0.9, "a blink should shut the eyes"
    assert 0.0 in blinks, "the eyes should be open most of the time"
    assert sum(1 for value in blinks if value > 0.5) < len(blinks) / 10


def test_sleeping_keeps_the_eyes_shut() -> None:
    sleepy = Presence(mood="asleep")

    for _ in range(20):
        assert sleepy.tick(0.05).blink == 1.0

    sleepy.set_mood("idle")
    assert sleepy.tick(0.05).blink == 0.0

    sleepy.set_mood("asleep")
    assert sleepy.tick(0.05).blink == 1.0
    sleepy.set_mood("idle")


def test_an_unknown_mood_is_refused() -> None:
    with pytest.raises(ValueError, match="unknown mood"):
        Presence().set_mood("angry")


def test_the_float_stays_inside_its_amplitude() -> None:
    presence = Presence(mood="idle")
    bobs = [presence.tick(0.05).bob for _ in range(200)]

    assert max(bobs) == pytest.approx(4.0, abs=0.05)
    assert min(bobs) == pytest.approx(-4.0, abs=0.05)


def test_a_tick_needs_time_to_pass() -> None:
    with pytest.raises(ValueError, match="dt must be positive"):
        Presence().tick(0)


def test_a_wander_target_stays_with_the_whole_sprite_on_screen() -> None:
    rng = random.Random(7)
    screen = (1920, 1080)

    for _ in range(200):
        x, y = wander_target(1900, 1000, 200, 190, screen, rng)
        assert 0 <= x <= screen[0] - 200
        assert 0 <= y <= screen[1] - 190


def test_the_sprite_moves_towards_its_target_without_passing_it() -> None:
    assert approach((0, 0), (10, 0), 3) == (3, 0)
    assert approach((9, 0), (10, 0), 3) == (10, 0)
    assert approach((5, 5), (5, 5), 3) == (5, 5)

    with pytest.raises(ValueError, match="step must be positive"):
        approach((0, 0), (1, 1), 0)
