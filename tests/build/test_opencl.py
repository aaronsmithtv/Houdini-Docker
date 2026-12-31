import os

import docker

DOCKER_USER = os.environ.get("DOCKER_USER")
DOCKER_REPO = os.environ.get("DOCKER_REPO")

build_repo = f"{DOCKER_USER}/{DOCKER_REPO}"
build_tag = os.environ.get("IMAGE_TAG", "latest")


def test_opencl_device_found():
    """
    Ensure that Houdini finds an OpenCL device with the image's default settings,
    without falling back from an invalid vendor. This doesn't need a license.
    """
    client = docker.from_env()
    # images.pull() hides errors raised mid-download, so check each message instead
    for message in client.api.pull(build_repo, tag=build_tag, stream=True, decode=True):
        assert "error" not in message, message["error"]

    log = client.containers.run(
        image=f"{build_repo}:{build_tag}",
        command='/bin/sh -c "Xvfb :99 & sleep 2; hgpuinfo -c"',
        stderr=True,
    )

    log_output = log.decode("utf-8")

    assert "OpenCL Device" in log_output
    assert "Invalid OpenCL platform vendor" not in log_output
