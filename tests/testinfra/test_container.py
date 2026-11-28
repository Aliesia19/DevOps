def test_application_files(host):
    assert host.file("/app/app.py").exists
    assert host.file("/app/app/__init__.py").exists
    assert host.file("/app/requirements.txt").exists


def test_application_process(host):
    process = host.process.get(comm="python")

    assert process is not None
    assert process.user == "app"


def test_application_port(host):
    socket = host.socket("tcp://0.0.0.0:8000")

    assert socket.is_listening


def test_application_user(host):
    assert host.check_output("id -u") != "0"

    assert host.user("app").exists