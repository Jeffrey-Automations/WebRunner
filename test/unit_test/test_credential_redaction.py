"""Credentials stay out of the log and of what a run prints."""
import pytest

from je_web_runner.utils.executor.action_executor import executor
from je_web_runner.utils.logging.redaction import (
    MASKED_VALUE,
    mask_record_key,
    mask_secrets,
    mask_text,
    names_a_secret,
)


@pytest.mark.parametrize("name", ["password", "client_secret", "access_token", "Authorization", "X-Api-Key", "otp"])
def test_names_that_hold_a_secret(name):
    assert names_a_secret(name)


@pytest.mark.parametrize("name", ["password_env", "token_url", "max_tokens", "token_count", "username", "selector"])
def test_names_that_only_describe_a_secret(name):
    assert not names_a_secret(name)


def test_nested_arguments_are_masked_in_a_copy():
    action = ["WR_http_post", {"url": "https://bob:pw1@x.test/?api_key=k1&page=2",
                               "headers": {"Authorization": "Bearer t1", "Accept": "a/b"},
                               "json_body": [{"password": "pw2", "otp": 123456}]}]
    masked = mask_secrets(action)
    assert masked[1]["url"] == f"https://bob:{MASKED_VALUE}@x.test/?api_key={MASKED_VALUE}&page=2"
    assert masked[1]["headers"] == {"Authorization": MASKED_VALUE, "Accept": "a/b"}
    assert masked[1]["json_body"] == [{"password": MASKED_VALUE, "otp": MASKED_VALUE}]
    assert action[1]["json_body"][0]["password"] == "pw2"


def test_a_placeholder_and_an_empty_value_stay_readable():
    arguments = {"password": "${ENV.PASSWORD}", "token": "", "secret": None, "api_key": True}
    assert mask_secrets(arguments) == arguments


def test_cookie_values_are_masked_and_form_fields_are_not():
    pairs = [{"name": "sid", "value": "s1", "domain": "x.test"}, {"name": "city", "value": "Taipei"}]
    assert [pair["value"] for pair in mask_secrets(pairs)] == [MASKED_VALUE, "Taipei"]


def test_a_url_inside_an_error_message_is_masked_up_to_its_end():
    text = "GET https://x.test/a?access_token=abc failed: 'https://u:p@y.test'"
    assert mask_text(text) == (
        f"GET https://x.test/a?access_token={MASKED_VALUE} failed: 'https://u:{MASKED_VALUE}@y.test'")


def test_an_authorization_header_inside_text_is_masked():
    text = "sent {'Authorization': 'Bearer abc.def', 'Accept': 'a/b'}; authorization: xyz"
    assert mask_text(text) == (f"sent {{'Authorization': 'Bearer {MASKED_VALUE}', 'Accept': 'a/b'}}; "
                               f"authorization: {MASKED_VALUE}")


def test_the_key_of_a_record_keeps_its_shape():
    assert mask_record_key("execute: ['WR_x', {'password': 'a'}] #2") == (
        f"execute: ['WR_x', {{'password': '{MASKED_VALUE}'}}] #2")
    assert mask_record_key("execute: not data") == "execute: not data"


def test_a_failed_and_a_passed_action_do_not_print_or_log_the_password(capsys, caplog):
    def sign_in(password, fail=False):
        if fail:
            raise ValueError("GET https://x.test/?token=tok-1 refused")
        return {"access_token": "tok-2", "user": "bob"}

    executor.event_dict["WR_test_sign_in"] = sign_in
    caplog.set_level("INFO", logger="je_web_runner")
    try:
        records = executor.execute_action([
            ["WR_test_sign_in", {"password": "hunter2"}],
            ["WR_test_sign_in", {"password": "hunter2", "fail": True}],
        ])
    finally:
        del executor.event_dict["WR_test_sign_in"]
    printed = capsys.readouterr()
    seen = printed.out + printed.err + caplog.text
    assert "sign_in" in seen
    assert not [secret for secret in ("hunter2", "tok-1", "tok-2") if secret in seen]
    assert records["execute: ['WR_test_sign_in', {'password': 'hunter2'}]"]["access_token"] == "tok-2"
