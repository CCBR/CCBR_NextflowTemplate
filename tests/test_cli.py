import csv
import pathlib
import subprocess
from unittest.mock import Mock

from click.testing import CliRunner

from src.__main__ import cli, repo_base

import pytest

TOOL_CLI = pathlib.Path(__file__).resolve().parents[1] / "bin" / "tool_name"


def run_cli(cwd, *args):
    result = subprocess.run(
        [str(TOOL_CLI), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
        timeout=180,
    )
    assert result.returncode == 0, (
        f"Command failed: {result.args}\n"
        f"stdout:\n{result.stdout}\n"
        f"stderr:\n{result.stderr}"
    )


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


def test_cache_calls_shared_helper(monkeypatch, tmp_path):
    cache_images = Mock(
        side_effect=[
            ["example/a:1", "example/z:1"],
            ["/images/example-a-1.img"],
        ]
    )
    monkeypatch.setattr(
        "src.__main__.ccbr_tools.pipeline.nextflow.cache_images", cache_images
    )
    runner = CliRunner()
    destination = tmp_path / "custom cache"

    dry_run = runner.invoke(
        cli, ["cache", "--dry-run", "--sif-cache", str(destination)]
    )
    assert dry_run.exit_code == 0, dry_run.output
    assert dry_run.output.splitlines() == ["example/a:1", "example/z:1"]
    cache_images.assert_called_once_with(
        nextfile_path=repo_base("main.nf"),
        destination=destination,
        dry_run=True,
    )

    result = runner.invoke(cli, ["cache"])
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == ["/images/example-a-1.img"]
    assert cache_images.call_args_list[1].kwargs == {
        "nextfile_path": repo_base("main.nf"),
        "destination": None,
        "dry_run": False,
    }


def test_cache_reports_helper_failure(monkeypatch):
    monkeypatch.setattr(
        "src.__main__.ccbr_tools.pipeline.nextflow.cache_images",
        Mock(side_effect=RuntimeError("Nextflow inspection failed: Cannot pull image")),
    )

    result = CliRunner().invoke(cli, ["cache"])

    assert result.exit_code == 1
    assert (
        "Error: Container caching failed: Nextflow inspection failed: Cannot pull image"
        in result.output
    )


def test_stub_run_publishes_outputs(tmp_path):
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    run_cli(tmp_path, "init", "--output", str(output_dir))
    run_cli(
        tmp_path,
        "run",
        "--output",
        str(output_dir),
        "--mode",
        "local",
        "-c",
        "conf/ci_stub.config",
        "-stub",
        "--outputDir",
        "results/ci",
    )

    results_dir = output_dir / "results/ci"
    input_file = results_dir / "yeet/input.txt"
    assert input_file.is_symlink()
    assert input_file.read_text().strip() == "assets/samplesheet.csv"

    pipeline_info = results_dir / "pipeline_info"
    assert (pipeline_info / "bco.json").stat().st_size > 0
    assert (pipeline_info / "dag.html").stat().st_size > 0

    with (pipeline_info / "software_versions.csv").open(newline="") as report:
        versions = list(csv.DictReader(report))

    bash_version = next(
        (
            row["version"]
            for row in versions
            if row["process"] == "yeet" and row["tool"] == "bash"
        ),
        None,
    )
    assert bash_version and bash_version[0].isdigit()


@pytest.mark.parametrize(
    "config_args",
    [("-c", "conf/test.config"), ("-profile", "test")],
    ids=["config-file", "profile"],
)
def test_stub_run_respects_test_output_dir(tmp_path, config_args):
    run_cli(tmp_path, "init")
    run_cli(
        tmp_path,
        "run",
        "--mode",
        "local",
        *config_args,
        "-stub",
        "--input",
        "assets/samplesheet.csv",
    )

    assert (tmp_path / "results/test/yeet/input.txt").is_file()
    assert (tmp_path / "results/test/pipeline_info/software_versions.csv").is_file()
    assert not (tmp_path / "results/yeet/input.txt").exists()
