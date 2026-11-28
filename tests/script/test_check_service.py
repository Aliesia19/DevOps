
import subprocess

from check_service import main


def test_service_success(monkeypatch, capsys):
    monkeypatch.setenv("EXPECTED_RELEASE", "devops6-student-12")

    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args,
            returncode=0,
            stdout="devops6-student-12",
            stderr=""
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    result = main()

    assert result == 0
    assert "SUCCESS" in capsys.readouterr().out


def test_service_curl_error(monkeypatch):
    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args,
            returncode=7,
            stdout="",
            stderr="Connection refused"
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    result = main()

    assert result == 1


def test_service_timeout(monkeypatch):
    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd=args,
            timeout=5
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    result = main()

    assert result == 2


def test_service_wrong_release(monkeypatch):
    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args,
            returncode=0,
            stdout="some-other-release",
            stderr=""
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    result = main()

    assert result == 1
