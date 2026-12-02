
import testinfra


def test_container_files():
    host = testinfra.get_host("docker://independentwork7-v1")

    assert host.file("/app/app.py").exists
    assert host.file("/app/requirements.txt").exists


def test_container_python_version():
    host = testinfra.get_host("docker://independentwork7-v1")

    version = host.check_output("python --version")

    assert version.startswith("Python 3.15")


def test_container_flask_installed():
    host = testinfra.get_host("docker://independentwork7-v1")

    flask_version = host.check_output(
        "python -c \"import flask; print(flask.__version__)\""
    )

    assert flask_version.startswith("3.1.")


def test_container_application_port():
    host = testinfra.get_host("docker://independentwork7-v1")

    result = host.run(
        "python -c \"import socket; "
        "connection = socket.create_connection(('127.0.0.1', 5000), timeout=3); "
        "connection.close()\""
    )

    assert result.rc == 0


