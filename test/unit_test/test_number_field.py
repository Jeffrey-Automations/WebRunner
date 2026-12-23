"""The numeric fields of recorded data: defaults, conversion, and the module's own error for anything else."""
import pytest

from je_web_runner.utils.background_sync_assert.sync import BackgroundSyncAssertError
from je_web_runner.utils.background_sync_assert.sync import parse_log as parse_sync_log
from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.inp_tracker.tracker import InpTrackerError
from je_web_runner.utils.inp_tracker.tracker import parse_log as parse_inp_log
from je_web_runner.utils.json.number_field import float_field, int_field
from je_web_runner.utils.webrtc_assert.peer import WebRtcAssertError, aggregate_stats


class _FieldError(WebRunnerException):
    pass


@pytest.mark.parametrize("record", [{}, {"n": None}, {"n": ""}, {"n": 0}])
def test_a_missing_or_empty_value_is_the_default(record):
    assert float_field(record, "n", _FieldError) == 0
    assert int_field(record, "n", _FieldError) == 0
    assert float_field(record, "n", _FieldError, default=1) == 1
    assert int_field(record, "n", _FieldError, default=7) == 7


def test_numbers_and_their_text_are_converted():
    assert float_field({"n": "2.5"}, "n", _FieldError) == pytest.approx(2.5)
    assert int_field({"n": 2.9}, "n", _FieldError) == 2
    assert isinstance(float_field({"n": 3}, "n", _FieldError), float)


@pytest.mark.parametrize("value", ["soon", [1], {"a": 1}])
def test_anything_else_is_the_callers_error_and_names_the_field(value):
    for read in (float_field, int_field):
        with pytest.raises(_FieldError, match="ts_ms must be a number"):
            read({"ts_ms": value}, "ts_ms", _FieldError)


def test_an_infinite_count_is_the_callers_error():
    with pytest.raises(_FieldError, match="n must be a number"):
        int_field({"n": float("inf")}, "n", _FieldError)


def test_parsers_raise_their_own_error():
    with pytest.raises(BackgroundSyncAssertError, match="ts must be a number"):
        parse_sync_log({"fired": [{"tag": "a", "ts": "soon"}]})
    with pytest.raises(WebRtcAssertError, match="packetsLost must be a number"):
        aggregate_stats([{"type": "inbound-rtp", "kind": "audio", "packetsLost": "many"}])
    with pytest.raises(InpTrackerError, match="startTime must be a number"):
        parse_inp_log([{"duration_ms": 10, "startTime": "soon"}])


def test_an_interaction_without_a_readable_duration_is_still_skipped():
    assert [event.duration_ms for event in parse_inp_log([{"duration_ms": "soon"}, {"duration_ms": 12}])] == [12]
