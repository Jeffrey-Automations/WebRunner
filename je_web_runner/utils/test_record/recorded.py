"""
把函式呼叫與動作寫進測試紀錄
Adds calls to the shared test record: a decorator for methods, and the executor's own record of an action.
"""
from __future__ import annotations

import functools
import inspect
from typing import Any, Callable

from je_web_runner.utils.logging.redaction import mask_secrets
from je_web_runner.utils.test_record.test_record_class import NO_EXCEPTION, record_action_to_list

# Commands that switch recording or write reports: not steps of the test.
_NOT_A_STEP = ("WR_set_record_enable", "WR_generate_")


def recorded_calls(prefix: str, hidden: tuple[str, ...] = ()) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    把每次呼叫寫進測試紀錄（成功或失敗），例外照常往外丟
    Decorate a method so each call is added to the test record as ``<prefix> <method>``
    with its bound arguments, on success and on failure; the method's own exception
    still propagates, so the action fails. Arguments named in ``hidden`` are recorded as
    ``"<hidden>"`` (cookie values, headers).
    """
    def decorator(method: Callable[..., Any]) -> Callable[..., Any]:
        signature = inspect.signature(method)

        @functools.wraps(method)
        def wrapper(self, *args: Any, **kwargs: Any) -> Any:
            params = dict(signature.bind(self, *args, **kwargs).arguments)
            params.pop("self", None)
            for name in hidden:
                if name in params:
                    params[name] = "<hidden>"
            try:
                result = method(self, *args, **kwargs)
            except Exception as error:
                record_action_to_list(f"{prefix} {method.__name__}", params, error)
                raise
            record_action_to_list(f"{prefix} {method.__name__}", params, None)
            return result

        return wrapper

    return decorator


def _is_failure(record: dict) -> bool:
    return record.get("program_exception", NO_EXCEPTION) != NO_EXCEPTION


def _action_params(arguments: list) -> dict[str, Any]:
    """The arguments of an action as written: its keyword arguments, and positional ones under ``args``."""
    params: dict[str, Any] = {}
    for argument in arguments:
        if isinstance(argument, dict):
            params.update(argument)
        elif isinstance(argument, list):
            params["args"] = argument
    return mask_secrets(params)


def record_action_outcome(action: Any, records: list[dict], error: Exception | None = None) -> None:
    """
    為沒有留下紀錄的動作補一筆
    Record ``action`` under its command name when nothing it did recorded the outcome: a check of a
    variable, an HTTP or database command, or an unknown command makes no wrapper call, and a report
    without it would hide its failure.

    :param records: what the action recorded. A failure needs one failed record among them, a success any.
    :param error: why the action failed; ``None`` for a success.
    """
    if any(_is_failure(record) for record in records) if error is not None else bool(records):
        return
    name = action[0] if isinstance(action, list) and action and isinstance(action[0], str) else "invalid action"
    if error is None and name.startswith(_NOT_A_STEP):
        return
    record_action_to_list(name, _action_params(action[1:]) if isinstance(action, list) else None, error)
