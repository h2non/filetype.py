import sys

import pytest

from filetype import __version__
from filetype.__main__ import main


def test_cli_version(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    for flag in ("--version", "-v"):
        monkeypatch.setattr(sys, "argv", ["filetype", flag])
        with pytest.raises(SystemExit) as exc_info:
            main()
        assert exc_info.value.code == 0
        captured = capsys.readouterr()
        assert f"filetype {__version__}" in captured.out


def test_cli_guess_known_and_unknown(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path
) -> None:
    unknown_file = tmp_path / "plain.txt"
    unknown_file.write_text("hello world", encoding="utf-8")

    monkeypatch.setattr(sys, "argv", ["filetype", "tests/fixtures/sample.jpg", str(unknown_file)])
    main()
    captured = capsys.readouterr()
    assert "tests/fixtures/sample.jpg: jpg (image/jpeg)" in captured.out
    assert f"{unknown_file}: File type determination failure." in captured.out
