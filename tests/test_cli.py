import subprocess
from unittest.mock import Mock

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
