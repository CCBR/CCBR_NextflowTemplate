import json
import subprocess
from unittest.mock import Mock

import ccbr_tools.pipeline.hpc
import pytest
from click.testing import CliRunner

from src.__main__ import cli, repo_base


def test_help():
    output = subprocess.run(
        "bin/tool_name --help", capture_output=True, shell=True, text=True, check=False
    ).stdout
    assert "TOOL_NAME" in output


def test_version():
    output = subprocess.run(
        "bin/tool_name --version",
        capture_output=True,
        shell=True,
        text=True,
        check=False,
    ).stdout
    assert "tool_name, version " in output


def test_citation():
    output = subprocess.run(
        "bin/tool_name --citation",
        capture_output=True,
        shell=True,
        text=True,
        check=False,
    ).stdout
    assert "@misc{" in output


def test_subcommands_help():
    assert all(
        f"tool_name {cmd} [OPTIONS]"
        in subprocess.run(
            f"bin/tool_name {cmd} --help",
            capture_output=True,
            shell=True,
            text=True,
            check=False,
        ).stdout
        for cmd in ["run", "init", "cache"]
    )


@pytest.mark.parametrize(
    ("site", "profile"),
    [
        ("biowulf", "biowulf"),
        ("frce", "frce"),
        ("unknown", "singularity"),
        ("gha", "singularity"),
    ],
)
def test_cache_inspection(monkeypatch, tmp_path, site, profile):
    monkeypatch.setattr(
        "ccbr_tools.pipeline.nextflow.get_hpc",
        lambda: ccbr_tools.pipeline.hpc.get_hpc(debug=site),
    )
    command = [
        "nextflow",
        "inspect",
        str(repo_base("main.nf")),
        "-profile",
        profile,
        "-format",
        "json",
    ]
    inspect = Mock(
        side_effect=[
            subprocess.CompletedProcess(
                command,
                0,
                json.dumps(
                    {
                        "processes": [
                            {"container": "example/z:1"},
                            {"container": "example/a:1"},
                            {"container": "example/z:1"},
                            {"container": None},
                        ]
                    }
                ),
            ),
            subprocess.CompletedProcess(
                command,
                0,
                json.dumps({"processes": [{"container": "/images/example-a-1.img"}]}),
            ),
        ]
    )
    monkeypatch.setattr("src.__main__.subprocess.run", inspect)
    runner = CliRunner()
    destination = tmp_path / "custom cache"

    dry_run = runner.invoke(
        cli, ["cache", "--dry-run", "--sif-cache", str(destination)]
    )
    assert dry_run.exit_code == 0, dry_run.output
    assert dry_run.output.splitlines() == ["example/a:1", "example/z:1"]
    inspect.assert_called_once_with(
        [*command, f"--sif_cache={destination}"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert not destination.exists()

    result = runner.invoke(cli, ["cache"])
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == ["/images/example-a-1.img"]
    inspect.assert_called_with(
        [*command, "-concretize"], check=True, capture_output=True, text=True
    )


def test_cache_reports_nextflow_failure(monkeypatch):
    monkeypatch.setattr("ccbr_tools.pipeline.nextflow.get_hpc", lambda: None)
    monkeypatch.setattr(
        "src.__main__.subprocess.run",
        Mock(
            side_effect=subprocess.CalledProcessError(
                1, ["nextflow", "inspect"], output="Cannot pull image", stderr=""
            )
        ),
    )

    result = CliRunner().invoke(cli, ["cache"])

    assert result.exit_code == 1
    assert "Error: Container caching failed: Cannot pull image" in result.output
