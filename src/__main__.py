"""Entrypoint for the pipeline CLI."""

import logging
import os
import pathlib

import ccbr_tools.pipeline.nextflow
import ccbr_tools.pkg_util
import cffconvert.cli.cli
import click


def repo_base(*paths):
    basedir = pathlib.Path(__file__).absolute().parent.parent
    return basedir.joinpath(*paths)


def _read_manifest() -> dict[str, str]:
    path = repo_base("nextflow.config")
    try:
        return ccbr_tools.pipeline.nextflow.get_manifest(path)
    except (OSError, ValueError) as error:
        logging.getLogger(__name__).warning("Could not read %s: %s", path, error)
        return {}


_manifest = _read_manifest()
_manifest_name = _manifest.get("name", "").strip()
_pipeline_name = _manifest_name.rsplit("/", 1)[-1] or "pipeline"
_pipeline_repo = _manifest_name if "/" in _manifest_name else None
_description = (
    _manifest.get("description", "").strip() or f"Run the {_pipeline_name} workflow."
)
_homepage = _manifest.get("homePage", "").strip()


def print_citation_flag(ctx, param, value):
    if not value or ctx.resilient_parsing:
        return
    ccbr_tools.pkg_util.print_citation(
        citation_file=repo_base("CITATION.cff"), output_format="bibtex"
    )
    ctx.exit()


@click.group(
    cls=ccbr_tools.pkg_util.CustomClickGroup,
    context_settings={"help_option_names": ["-h", "--help"]},
    help="\n\n".join(
        line
        for line in (
            _description,
            f"docs: {_homepage}" if _homepage else "",
            "Run a command with --help for more options.",
        )
        if line
    ),
)
@click.version_option(
    ccbr_tools.pkg_util.get_version(repo_base=repo_base),
    "-v",
    "--version",
    is_flag=True,
)
@click.option(
    "-c",
    "--citation",
    callback=print_citation_flag,
    is_eager=True,
    is_flag=True,
    expose_value=False,
    help="Print the citation in bibtex format and exit.",
)
def cli():
    pass


help_msg_extra = """
\b
Nextflow options:
-profile <profile>    Nextflow profile to use (e.g. test)
-params-file <file>   Nextflow params file to use (e.g. assets/params.yml)
-preview              Preview the processes that will run without executing them

\b
EXAMPLES:
Execute with slurm:
  {command} --output path/to/outdir --mode slurm
Preview the processes that will run:
  {command} --output path/to/outdir --mode local -preview
Add nextflow args (anything supported by `nextflow run`):
  {command} --output path/to/outdir --mode slurm -profile test
  {command} --output path/to/outdir --mode slurm -profile test -params-file assets/params.yml
"""


class RunCommand(click.Command):
    def format_epilog(self, ctx, formatter):
        formatter.write_paragraph()
        formatter.write_text(self.epilog.format(command=ctx.command_path))


_output_help = (
    "Output directory for init and run (Nextflow launchDir). "
    "Defaults to your current working directory."
)


@click.command(
    cls=RunCommand,
    epilog=help_msg_extra,
    context_settings={
        "help_option_names": ["-h", "--help"],
        "ignore_unknown_options": True,
    },
)
@click.option(
    "--main",
    "main_path",
    help="Path to main.nf or the pipeline repository from manifest.name. Defaults to the installed workflow.",
    type=str,
    default=repo_base("main.nf"),
    show_default=True,
    hidden=True,
)
@click.option(
    "--output",
    help=_output_help,
    type=click.Path(file_okay=False, dir_okay=True, writable=True),
    default=pathlib.Path.cwd(),
    show_default=False,
)
@click.option(
    "--mode",
    "_mode",
    help="Run mode (slurm, local)",
    type=str,
    default="slurm",
    show_default=True,
)
@click.option(
    "--forceall",
    "-F",
    "force_all",
    help="Force all processes to run (i.e. do not use nextflow -resume)",
    is_flag=True,
    default=False,
    show_default=True,
)
@click.argument("nextflow_args", nargs=-1)
@click.pass_context
def run(ctx, main_path, output, _mode, force_all, **kwargs):
    """
    Run the workflow.

    Use the init command to initialize the output directory before running.
    """
    if main_path != _pipeline_repo:
        if not os.path.exists(main_path):
            raise FileNotFoundError(
                f"Path to the pipeline main.nf file not found: {main_path}"
            )
        main_path = pathlib.Path(main_path).resolve(strict=True)
    output_dir = output if isinstance(output, pathlib.Path) else pathlib.Path(output)
    if not output_dir.is_dir() or not (output_dir / "nextflow.config").exists():
        raise FileNotFoundError(
            f"output directory not initialized: {output_dir}. "
            f"Hint: run `{ctx.find_root().info_name} init --output {output_dir}`"
        )
    current_wd = os.getcwd()
    try:
        os.chdir(output_dir)

        ccbr_tools.pipeline.nextflow.run(
            nextfile_path=main_path,
            mode=_mode,
            force_all=force_all,
            pipeline_name=_pipeline_name,
            **kwargs,
        )
    finally:
        os.chdir(current_wd)


@click.command()
@click.option(
    "--output",
    help=_output_help,
    type=click.Path(file_okay=False, dir_okay=True, writable=True),
    default=pathlib.Path.cwd(),
    show_default=False,
)
def init(output, **kwargs):
    """Initialize the working directory by copying the system default config files"""
    ccbr_tools.pipeline.nextflow.init(
        output, repo_base=repo_base, pipeline_name=_pipeline_name
    )


@click.command()
@click.option(
    "--sif-cache",
    "--sif_cache",
    type=click.Path(file_okay=False, path_type=pathlib.Path),
    help="Directory for downloaded images. Defaults to the selected profile's cache.",
)
@click.option(
    "--dry-run",
    "--dry_run",
    is_flag=True,
    help="List image references without pulling them.",
)
def cache(sif_cache, dry_run):
    """Cache workflow containers using the local cluster's Nextflow profile."""
    try:
        images = ccbr_tools.pipeline.nextflow.cache_images(
            nextfile_path=repo_base("main.nf"),
            destination=sif_cache,
            dry_run=dry_run,
        )
    except (OSError, RuntimeError) as error:
        raise click.ClickException(f"Container caching failed: {error}") from error

    for image in images:
        click.echo(image)


@click.command()
@click.argument(
    "citation_file",
    type=click.Path(exists=True),
    required=True,
    default=repo_base("CITATION.cff"),
)
@click.option(
    "--output-format",
    "-f",
    default="bibtex",
    help="Output format for the citation",
    type=cffconvert.cli.cli.options["outputformat"]["type"],
)
def cite(citation_file, output_format):
    """
    Print the citation in the desired format

    citation_file : Path to a file in Citation File Format (CFF) [default: the CFF for ccbr_tools]
    """
    ccbr_tools.pkg_util.print_citation(
        citation_file=citation_file, output_format=output_format
    )


cli.add_command(run)
cli.add_command(init)
cli.add_command(cache)
cli.add_command(cite)


def main(prog_name=None):
    cli(prog_name=prog_name)


if __name__ == "__main__":
    main()
