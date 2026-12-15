"""
限制路徑在工作目錄內
Keep a path that a caller (a command-line flag, an action file, an agent) hands in inside the working directory.
"""
from __future__ import annotations

import os
from pathlib import Path


def inside_working_dir(path: str | os.PathLike[str], what: str, error: type[Exception]) -> Path:
    """
    回傳 ``path`` 在工作目錄內的完整路徑；不在工作目錄內就丟出 ``error``
    Return ``path`` resolved against the working directory, or raise ``error`` when it leads outside it.

    A relative ``path`` is taken from the working directory; an absolute one must already lie below it.
    Symbolic links are followed before the check, so a link that points out of the directory is refused too.

    :param path: 呼叫端給的路徑 / the path the caller gave
    :param what: 錯誤訊息裡的名稱 / what the path is for, used in the error message
    :param error: 路徑在工作目錄外時丟出的例外類別 / the exception class raised for a path outside the directory
    :return: 解析後的路徑 / the resolved path
    """
    base = os.path.realpath(os.getcwd())
    target = os.path.realpath(os.path.join(base, os.fspath(path)))
    # 用前綴比對，另一個磁碟機或同名前綴的兄弟目錄（/work 與 /work2）都不會通過
    # A prefix check with the separator: another drive, or a sibling such as /work2 for /work, never passes
    if target != base and not target.startswith(base.rstrip(os.sep) + os.sep):
        raise error(f"{what}: {os.fspath(path)!r} is outside the working directory {base}")
    return Path(target)
