"""Automatic speed calibration (0.12): the rules, the storage and the engine's sweep."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest

from audd_local_recognizer import speed_calibration as sc
from audd_local_recognizer.audd_client import AudDNoMatch
from audd_local_recognizer.speed_calibration import (
    CALIBRATED,
    TENTATIVE,
    UNCALIBRATED,
    SpeedCalibration,
    load_calibrations,
    save_calibration,
    start_from_setting,
)

if TYPE_CHECKING:
    from pathlib import Path

# ----------------------------------------------------------------------------- the rules


def test_a_sweep_goes_outwards_from_the_estimate_and_alternates_its_first_side() -> None:
    cal = SpeedCalibration()
    speeds = cal.sweep_speeds()
    assert speeds[:4] == [-0.5, 0.5, -1.0, 1.0]
    assert len(speeds) == 20
    assert min(speeds) == -5.0
    assert max(speeds) == 5.0
    cal.record_dry_sweep(now=0.0)
    assert cal.sweep_speeds()[:2] == [0.5, -0.5]  # no side is preferred


def test_a_window_of_two_or_more_speeds_calibrates_at_its_centre() -> None:
    cal = SpeedCalibration()
    cal.record_window(-2.0, -1.0)
    assert cal.state == CALIBRATED
    assert cal.estimate == -1.5


def test_a_lone_speed_is_tentative_until_an_identification_confirms_it() -> None:
    cal = SpeedCalibration()
    cal.record_window(-1.5, -1.5)
    assert cal.state == TENTATIVE
    assert not cal.sweep_allowed(now=0.0)
    cal.record_hit(-1.5)
    assert cal.state == CALIBRATED


def test_a_tentative_estimate_that_keeps_missing_is_dropped() -> None:
    cal = SpeedCalibration()
    cal.record_window(2.0, 2.0)  # e.g. one of AudD's rare wrong songs
    assert not cal.record_missed_track()
    assert cal.record_missed_track()
    assert cal.state == UNCALIBRATED
    assert cal.sweep_allowed(now=0.0)


def test_identifications_move_the_estimate_towards_their_speed() -> None:
    cal = SpeedCalibration(estimate=-1.5, state=CALIBRATED)
    cal.record_hit(-0.5)
    assert cal.estimate == pytest.approx(-1.2)
    cal.record_hit(-0.5)
    assert cal.estimate == pytest.approx(-0.99)
    assert cal.hits == 2


def test_an_uncalibrated_source_learns_nothing_from_a_hit() -> None:
    cal = SpeedCalibration()
    cal.record_hit(-3.0)
    assert cal.estimate == 0.0
    assert cal.state == UNCALIBRATED


def test_dry_sweeps_pause_the_calibration_for_a_day() -> None:
    cal = SpeedCalibration()
    cal.record_dry_sweep(now=100.0)
    assert cal.sweep_allowed(now=101.0)
    cal.record_dry_sweep(now=200.0)
    assert not cal.sweep_allowed(now=201.0)
    assert cal.sweep_allowed(now=200.0 + sc.DRY_SWEEP_PAUSE_SECONDS)
    assert cal.dry_sweeps == 0


def test_retries_try_the_estimate_and_its_neighbours_on_both_sides() -> None:
    cal = SpeedCalibration(estimate=-1.5, state=CALIBRATED)
    assert [cal.attempt_speed(n) for n in range(1, 8)] == [-1.5, -2.0, -1.0, -1.5, -2.5, -0.5, -1.5]


def test_a_correction_the_user_set_counts_as_calibrated() -> None:
    assert start_from_setting(-1.5) == SpeedCalibration(estimate=-1.5, state=CALIBRATED)
    assert start_from_setting(0.0).state == UNCALIBRATED


def test_calibrations_are_stored_per_source(tmp_path: Path) -> None:
    path = tmp_path / sc.CALIBRATION_FILENAME
    assert load_calibrations(path) == {}
    save_calibration(path, "turntable", SpeedCalibration(estimate=-1.5, state=CALIBRATED))
    save_calibration(path, "tape", SpeedCalibration(estimate=0.75, state=TENTATIVE))
    loaded = load_calibrations(path)
    assert loaded["turntable"].estimate == -1.5
    assert loaded["tape"].state == TENTATIVE


@pytest.mark.parametrize(
    "content",
    ["not json", "[]", json.dumps({"x": {"state": "weird"}}), json.dumps({"x": {"estimate": "a"}})],
)
def test_a_damaged_calibration_starts_over(tmp_path: Path, content: str) -> None:
    path = tmp_path / sc.CALIBRATION_FILENAME
    path.write_text(content)
    assert all(c == SpeedCalibration() for c in load_calibrations(path).values())


# ----------------------------------------------------------------------------- the engine


async def test_the_first_miss_sweeps_and_calibrates_at_the_window_centre(make_harness: Any) -> None:
    """A turntable that needs -1.5 % (AudD accepts -2.0..-1.0 %), on a fresh install."""
    h = make_harness(audd_window=(-2.0, -1.0), speed_calibration=SpeedCalibration(), samples=[])
    await h.play(1, 30)
    cal = h.engine.calibration
    assert cal.state == CALIBRATED
    # 0 % missed; sweep -0.5, +0.5, -1.0 (hit); edges -1.25, -1.5 (hit, 2 steps at most) and
    # -0.75 (miss): the centre of what was measured; later identifications refine it
    assert cal.estimate == pytest.approx(-1.25)
    assert h.wav_speeds == [0.0, -0.5, 0.5, -1.0, -1.25, -1.5, -0.75]
    assert h.published[-1]["title"] == "Song 1"
    assert h.calibration_saves[-1]["state"] == CALIBRATED
    # the next unknown track asks AudD at the estimate, and is identified at once
    await h.quiet(3)
    calls = len(h.wav_speeds)
    await h.play(2, 30)
    assert h.wav_speeds[calls:] == [-1.25]
    assert h.published[-1]["title"] == "Song 2"


async def test_a_lone_sweep_hit_is_confirmed_by_the_next_track(make_harness: Any) -> None:
    h = make_harness(audd_window=(-1.6, -1.4), speed_calibration=SpeedCalibration())
    await h.play(1, 30)
    assert h.engine.calibration.state == TENTATIVE
    assert h.engine.calibration.estimate == -1.5
    await h.quiet(3)
    await h.play(2, 30)
    assert h.engine.calibration.state == CALIBRATED


async def test_an_unknown_record_costs_at_most_two_sweeps_a_day(make_harness: Any) -> None:
    h = make_harness(audd_known=set(), speed_calibration=SpeedCalibration())
    for song in (1, 2, 3):
        await h.play(song, 30)
        await h.quiet(3)
    cal = h.engine.calibration
    assert cal.dry_sweeps == 2
    assert len(h.wav_speeds) == 3 + 2 * 20  # one attempt per track + two full sweeps
    h.now += sc.DRY_SWEEP_PAUSE_SECONDS
    await h.play(4, 30)
    assert len(h.wav_speeds) == 4 + 3 * 20


async def test_no_sweep_after_a_no_fingerprint_answer(make_harness: Any) -> None:
    """AudD error 300 (near-silence) says nothing about the speed."""
    h = make_harness(
        audd_script=[AudDNoMatch("error 300 (no fingerprint from the sample)")],
        speed_calibration=SpeedCalibration(),
    )
    await h.play(1, 30)
    assert h.wav_speeds == [0.0]
    assert h.engine.calibration.state == UNCALIBRATED


async def test_a_calibrated_source_does_not_sweep_and_keeps_learning(make_harness: Any) -> None:
    h = make_harness(
        audd_window=(-1.25, -0.75),
        speed_calibration=SpeedCalibration(estimate=-1.5, state=CALIBRATED),
    )
    await h.play(1, 90)  # attempts at 24, 54 and 84 s
    # -1.5 missed, -2.0 missed, -1.0 hit (the retry pattern), no sweep
    assert h.wav_speeds == [-1.5, -2.0, -1.0]
    assert h.engine.calibration.estimate == pytest.approx(-1.35)


async def test_without_calibration_the_setting_is_a_fixed_correction(make_harness: Any) -> None:
    h = make_harness(audd_known=set(), audd_speed_percent=-1.5)
    await h.play(1, 60)
    assert h.engine.calibration is None
    assert h.wav_speeds == [-1.5, -2.5]


async def test_a_sweep_hit_is_kept_when_the_track_ends_while_measuring(make_harness: Any) -> None:
    """The passage ends during the edge requests: the speed found is still learned (tentative)."""
    h = make_harness(audd_window=(-2.0, -1.0), speed_calibration=SpeedCalibration())
    engine = h.engine
    original = engine._sweep_request
    calls = 0

    async def ending(*args: Any) -> Any:
        nonlocal calls
        calls += 1
        if calls == 4:  # the first edge request: the track has ended meanwhile
            return False
        return await original(*args)

    engine._sweep_request = ending
    await h.play(1, 30)
    assert engine.calibration.state == TENTATIVE
    assert engine.calibration.estimate == -1.0
