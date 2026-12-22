import csv
import pathlib
import shutil
import subprocess
import sys
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from src.__main__ import cli, repo_base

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
    result = subprocess.run(
        [str(TOOL_CLI), "--help"], capture_output=True, text=True, check=True
    )
    assert "Usage: tool_name" in result.stdout
    assert "Commands:" in result.stdout


@pytest.mark.parametrize("with_config", [True, False])
def test_help_reads_metadata_from_installed_config(tmp_path, with_config):
    source = tmp_path / "src"
    source.mkdir()
    shutil.copyfile(repo_base("src", "__main__.py"), source / "__main__.py")
    shutil.copyfile(repo_base("VERSION"), tmp_path / "VERSION")
    if with_config:
        (tmp_path / "nextflow.config").write_text(
            "manifest {\n"
            '    name = "example/custom-pipeline"\n'
            '    description = "A description from the manifest."\n'
            '    homePage = "https://example.org/docs"\n'
            "}\n",
            encoding="utf-8",
        )

    result = subprocess.run(
        [sys.executable, "-m", "src", "--help"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    )
    if with_config:
        assert "A description from the manifest." in result.stdout
        assert "docs: https://example.org/docs" in result.stdout
    else:
        assert "Run the pipeline workflow." in result.stdout
        assert "Could not read" in result.stderr


def test_run_uses_invocation_name_and_manifest_repo(monkeypatch, tmp_path):
    monkeypatch.setattr("src.__main__._pipeline_repo", "example/custom-pipeline")
    monkeypatch.setattr("src.__main__._pipeline_name", "custom-pipeline")
    run_workflow = Mock()
    monkeypatch.setattr("src.__main__.ccbr_tools.pipeline.nextflow.run", run_workflow)
    runner = CliRunner()
    help_result = runner.invoke(cli, ["run", "--help"], prog_name="custom-cli")
    assert help_result.exit_code == 0, help_result.output
    assert "custom-cli run --output path/to/outdir --mode slurm" in help_result.output

    (tmp_path / "nextflow.config").touch()
    result = runner.invoke(
        cli,
        ["run", "--main", "example/custom-pipeline", "--output", str(tmp_path)],
    )
    assert result.exit_code == 0, result.exception
    run_workflow.assert_called_once_with(
        nextfile_path="example/custom-pipeline",
        mode="slurm",
        force_all=False,
        pipeline_name="custom-pipeline",
        nextflow_args=(),
    )


def test_run_resolves_local_workflow_before_changing_directory(monkeypatch, tmp_path):
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    workflow = checkout / "main.nf"
    workflow.touch()
    (tmp_path / "linked-checkout").symlink_to(checkout, target_is_directory=True)

    output_dir = tmp_path / "output"
    output_dir.mkdir()
    (output_dir / "nextflow.config").touch()
    monkeypatch.chdir(tmp_path)
    run_workflow = Mock()
    monkeypatch.setattr("src.__main__.ccbr_tools.pipeline.nextflow.run", run_workflow)

    result = CliRunner().invoke(
        cli,
        ["run", "--main", "linked-checkout/main.nf", "--output", str(output_dir)],
    )

    assert result.exit_code == 0, result.exception
    run_workflow.assert_called_once()
    assert run_workflow.call_args.kwargs["nextfile_path"] == workflow.resolve()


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


def test_cache_rejects_underscore_option(monkeypatch, tmp_path):
    cache_images = Mock(return_value=[])
    monkeypatch.setattr(
        "src.__main__.ccbr_tools.pipeline.nextflow.cache_images", cache_images
    )

    result = CliRunner().invoke(cli, ["cache", "--sif_cache", str(tmp_path)])

    assert result.exit_code == 2
    assert "No such option" in result.output
    assert "--sif_cache" in result.output
    cache_images.assert_not_called()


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
