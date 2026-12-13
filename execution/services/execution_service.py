import time

import docker


DOCKER_IMAGE = "programming-platform-runner"


def execute_code(
    source_code: str,
    input_data: str = "",
    timeout: int = 5
) -> dict:
    """
    Execute Python source code inside an isolated Docker container.
    """

    client = None
    container = None

    try:
        client = docker.from_env()

        container = client.containers.run(
            image=DOCKER_IMAGE,
            command=[
                "python",
                "-c",
                (
                    "import io, os, sys; "
                    "sys.stdin = io.StringIO(os.environ.get('PLATFORM_INPUT', '')); "
                    "exec(compile(sys.argv[1], '<user_code>', 'exec'))"
                ),
                source_code,
            ],
            environment={
                "PLATFORM_INPUT": input_data,
            },
            detach=True,
            network_disabled=True,
            mem_limit="128m",
            nano_cpus=500_000_000,
            pids_limit=64,
            read_only=True,
            tmpfs={
                "/tmp": "rw,noexec,nosuid,size=16m",
            },
            cap_drop=["ALL"],
            security_opt=["no-new-privileges"],
        )

        start_time = time.monotonic()

        while True:
            container.reload()

            if container.status in ("exited", "dead"):
                break

            elapsed_time = time.monotonic() - start_time

            if elapsed_time >= timeout:
                try:
                    container.kill()
                except docker.errors.APIError:
                    pass

                container.wait()

                return {
                    "status": "timeout",
                    "stdout": container.logs(stdout=True, stderr=False).decode(
                        "utf-8",
                        errors="replace"
                    ),
                    "stderr": container.logs(stdout=False, stderr=True).decode(
                        "utf-8",
                        errors="replace"
                    ),
                    "exit_code": None,
                    "execution_time": round(elapsed_time, 3),
                }

            time.sleep(0.1)

        result = container.wait()

        stdout = container.logs(stdout=True, stderr=False).decode(
            "utf-8",
            errors="replace"
        )

        stderr = container.logs(stdout=False, stderr=True).decode(
            "utf-8",
            errors="replace"
        )

        execution_time = time.monotonic() - start_time

        return {
            "status": "completed",
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": result["StatusCode"],
            "execution_time": round(execution_time, 3),
        }

    except docker.errors.DockerException as error:
        return {
            "status": "error",
            "stderr": "",
            "exit_code": None,
            "error": str(error),
        }

    finally:
        if container is not None:
            try:
                container.remove(force=True)
            except docker.errors.DockerException:
                pass

        if client is not None:
            client.close()
