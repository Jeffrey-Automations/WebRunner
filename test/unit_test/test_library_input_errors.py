"""Input that made a library fail with the wrong error, lose data, or act outside its directory."""
import json
import socket
import urllib.error
import urllib.request
from email.message import Message
from pathlib import Path

import pytest

from je_web_runner.utils.backend_log_correlator.correlator import (
    BackendLogCorrelatorError,
    CorrelatedLog,
    attach_to_failure_bundle,
)
from je_web_runner.utils.cross_tab_sync import sync_assertions
from je_web_runner.utils.email_render import render
from je_web_runner.utils.factories import factory
from je_web_runner.utils.graphql_n_plus_1.detect import GraphqlNPlus1Error, parse_rows
from je_web_runner.utils.streaming_chat_assert.stream import StreamingChatAssertError, parse_deltas
from je_web_runner.utils.test_auto_repair import repair
from je_web_runner.utils.tool_call_assert.tool import ToolCallAssertError, parse_calls
from je_web_runner.utils.visual_review.review_server import VisualReviewServer


# ---------- the parsers of recorded data -----------------------------------------------------------

def test_tool_call_arguments_may_be_the_json_text_a_provider_sends():
    calls = parse_calls([{"name": "search", "arguments": '{"query": "shoes", "limit": 3}', "call_id": "c1"},
                         {"name": "ping", "arguments": ""}])
    assert [call.arguments for call in calls] == [{"query": "shoes", "limit": 3}, {}]


@pytest.mark.parametrize("arguments", ['{"query": ', "[1, 2]", [1, 2], 7])
def test_tool_call_arguments_that_are_no_object_are_the_module_error(arguments):
    with pytest.raises(ToolCallAssertError, match="search"):
        parse_calls([{"name": "search", "arguments": arguments}])


@pytest.mark.parametrize("value", ["soon", [1], {"ms": 1}])
def test_a_time_that_is_no_number_is_the_module_error(value):
    with pytest.raises(StreamingChatAssertError, match="ts_ms"):
        parse_deltas([{"text": "hi", "ts_ms": value}])
    with pytest.raises(GraphqlNPlus1Error, match="ms"):
        parse_rows([{"sql": "select 1", "ms": value}])


def test_a_time_written_as_text_is_read():
    assert parse_deltas([{"text": "hi", "ts_ms": "12.5"}])[0].ts_ms == pytest.approx(12.5)
    assert parse_rows([{"sql": "select 1", "ms": None}])[0].ms == pytest.approx(0.0)


def test_a_mail_part_whose_payload_is_not_bytes_is_read_as_text():
    part = Message()
    part.get_payload = lambda *_args, **_kwargs: "already text"
    assert render._decode_payload(part) == "already text"


# ---------- test_auto_repair -----------------------------------------------------------------------

DOCUMENT = {"meta": {"tags": ["smoke"], "teardown": [["WR_quit"]]},
            "webdriver_wrapper": [["WR_to_url", {"url": "https://shop.example/"}]]}
REPAIRED = [["WR_to_url", {"url": "https://shop.example/new"}]]


def _plan():
    return repair.RepairPlan(summary="s", confidence=0.9, repaired_actions=REPAIRED, changes=[], risks=[])


def test_the_actions_of_a_document_with_meta_are_read(tmp_path):
    path = tmp_path / "checkout.json"
    path.write_text(json.dumps(DOCUMENT), encoding="utf-8")
    assert repair._load_actions(path) == DOCUMENT["webdriver_wrapper"]


def test_a_repair_keeps_the_meta_of_the_document(tmp_path):
    path = tmp_path / "checkout.json"
    path.write_text(json.dumps(DOCUMENT), encoding="utf-8")
    written = repair.apply_repair(path, _plan())
    assert json.loads(written.read_text(encoding="utf-8")) == {**DOCUMENT, "webdriver_wrapper": REPAIRED}


def test_a_repair_of_a_plain_list_stays_a_list(tmp_path):
    path = tmp_path / "checkout.json"
    path.write_text(json.dumps(DOCUMENT["webdriver_wrapper"]), encoding="utf-8")
    written = repair.apply_repair(path, _plan())
    assert json.loads(written.read_text(encoding="utf-8")) == REPAIRED


def test_an_object_without_actions_is_the_module_error(tmp_path):
    path = tmp_path / "checkout.json"
    path.write_text('{"meta": {}}', encoding="utf-8")
    with pytest.raises(repair.TestAutoRepairError):
        repair._load_actions(path)


# ---------- backend_log_correlator -----------------------------------------------------------------

@pytest.mark.parametrize("name", ["../outside.json", "..", "", "sub/logs.json", "sub{sep}logs.json", "{tmp}/abs.json"])
def test_the_log_file_stays_in_the_bundle(tmp_path, name):
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    # "{tmp}" is an absolute path inside the test's own directory, so a regression writes nowhere else.
    filename = name.format(tmp=tmp_path.as_posix(), sep=chr(92))
    with pytest.raises(BackendLogCorrelatorError, match="file name"):
        attach_to_failure_bundle(bundle, [], filename=filename)
    assert [path.name for path in tmp_path.rglob("*")] == ["bundle"]


def test_a_plain_file_name_is_written(tmp_path):
    log = CorrelatedLog(timestamp="t", level="info", service="api", message="m")
    assert attach_to_failure_bundle(tmp_path, [log], filename="api.json") == tmp_path / "api.json"
    assert json.loads((tmp_path / "api.json").read_text(encoding="utf-8"))[0]["message"] == "m"


# ---------- visual_review --------------------------------------------------------------------------

@pytest.fixture(name="review")
def _review(tmp_path):
    for name, content in (("baseline", b"old"), ("current", b"new")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "home.png").write_bytes(content)
    server = VisualReviewServer(str(tmp_path / "baseline"), str(tmp_path / "current"))
    server.start()
    yield server
    server.stop()


def _status(server, host, *, post=False):
    # What a browser sends after a DNS name of the attacker was rebound to 127.0.0.1: Host and Origin agree.
    url = f"http://127.0.0.1:{server.port}/"  # NOSONAR S5332 — loopback test server
    headers = {"Host": host, "Origin": f"http://{host}"}  # NOSONAR S5332 — loopback test server
    request = urllib.request.Request(url + ("accept" if post else ""), headers=headers,
                                     data=b"name=nothing.png" if post else None)
    try:
        with urllib.request.urlopen(request, timeout=5) as response:  # nosec B310 — loopback test server
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


@pytest.mark.parametrize("post", [False, True])
def test_a_page_under_a_rebound_name_gets_nothing(review, post):
    assert _status(review, f"evil.example:{review.port}", post=post) == 403
    assert Path(review.baseline_dir, "home.png").read_bytes() == b"old"


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "LOCALHOST", "[::1]", "192.168.1.20", socket.gethostname()])
def test_the_page_opens_under_the_names_of_this_machine(review, host):
    assert _status(review, f"{host}:{review.port}") == 200


# ---------- repeated warnings ----------------------------------------------------------------------

def test_a_missing_faker_is_reported_once_per_provider(monkeypatch):
    warnings = []
    monkeypatch.setattr(factory.web_runner_logger, "warning", warnings.append)

    def _missing(_method):
        raise ImportError("no faker")

    monkeypatch.setattr("je_web_runner.utils.test_data.faker_integration.fake_value", _missing)
    monkeypatch.setattr(factory, "_REPORTED_PROVIDERS", set())
    rows = factory.user_factory().build_batch(5) + factory.user_factory().build_batch(5)
    assert {row["name"] for row in rows} == {"user-name"}
    assert len(warnings) == 3  # name, email, password


def test_a_matcher_that_raises_is_reported_once_per_wait(monkeypatch):
    warnings = []
    monkeypatch.setattr(sync_assertions.web_runner_logger, "warning", warnings.append)
    monkeypatch.setattr(sync_assertions, "collect_broadcast_messages", lambda *_args: [{"data": None}, {"data": None}])
    ticks = iter(range(100))
    with pytest.raises(sync_assertions.CrossTabSyncError, match="timeout"):
        sync_assertions.wait_for_broadcast(
            object(), "cart", lambda data: data["kind"] == "add", timeout=5.0, poll_interval=1.0,
            sleep_fn=lambda _seconds: None, time_fn=lambda: next(ticks))
    assert len(warnings) == 1
