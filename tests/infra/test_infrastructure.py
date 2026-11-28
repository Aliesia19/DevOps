
import subprocess


CONTAINER = "devops6-web"


def docker_exec(command):
    return subprocess.run(
        [
            "docker",
            "exec",
            CONTAINER,
            "sh",
            "-c",
            command
        ],
        capture_output=True,
        text=True
    )


def test_nginx_configuration():
    result = docker_exec("nginx -t")
    assert result.returncode == 0, result.stderr


def test_required_files_exist():
    files = [
        "/usr/share/nginx/html/index.html",
        "/usr/share/nginx/html/health.json",
        "/etc/nginx/conf.d/default.conf",
    ]

    for path in files:
        result = docker_exec(f"test -f {path}")
        assert result.returncode == 0, (
            f"File does not exist or is not a file: {path}"
        )


def test_release_content():
    result = docker_exec(
        "cat /usr/share/nginx/html/index.html"
    )

    assert result.returncode == 0, result.stderr
    assert "devops7docker pull nginx:1.29.3-alpine-student-12" in result.stdout
