import os
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(
    shutil.which("nextflow") is None, reason="Nextflow is not installed"
)
@pytest.mark.parametrize(
    "profile, flags, custom_log, jobby_exit, task_failure, expected",
    [
        ("slurm,debug", [], None, 0, False, True),
        ("slurm", [], "custom nextflow.log", 17, False, True),
        ("slurm", [], None, 0, True, True),
        ("debug", [], None, 0, False, False),
        ("slurm", ["-preview"], None, 0, False, False),
        ("slurm", ["-stub"], None, 0, False, False),
    ],
)
def test_jobby_on_complete(
    tmp_path, profile, flags, custom_log, jobby_exit, task_failure, expected
):
    repo = Path(__file__).resolve().parents[1]
    config = tmp_path / "test.config"
    config.write_text(
        "process.executor = 'local'\n"
        + ("process.beforeScript = 'exit 9'\n" if task_failure else "")
    )
    jobby = tmp_path / "jobby"
    jobby.write_text(
        "#!/bin/sh\n"
        'test -f "$1" || exit 99\n'
        'printf "%s\\n" "$@" > jobby-args\n'
        f"exit {jobby_exit}\n"
    )
    jobby.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"}
    env.pop("NXF_LOG_FILE", None)
    if custom_log:
        env["NXF_LOG_FILE"] = custom_log

    run = subprocess.run(
        [
            "nextflow",
            "run",
            str(repo / "main.nf"),
            "-c",
            str(config),
            "-profile",
            profile,
            "--input",
            str(repo / "assets" / "samplesheet.csv"),
            *flags,
        ],
        cwd=tmp_path,
        check=False,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    output = run.stdout + run.stderr
    if task_failure:
        assert run.returncode != 0 and "exit status (9)" in output, output
    else:
        assert run.returncode == 0, output
    args = tmp_path / "jobby-args"
    if expected:
        assert args.read_text().splitlines() == [
            str(tmp_path / (custom_log or ".nextflow.log")),
            "--include-completed",
        ]
    else:
        assert not args.exists(), output
    if jobby_exit:
        assert f"jobby exited with status {jobby_exit}" in output
