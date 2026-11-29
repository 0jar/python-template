from __future__ import annotations

import pytest

from my_package import __version__
from my_package.cli import main


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
  with pytest.raises(SystemExit) as exc_info:
    main(["--version"])
  assert exc_info.value.code == 0
  assert f"my-package {__version__}" in capsys.readouterr().out
