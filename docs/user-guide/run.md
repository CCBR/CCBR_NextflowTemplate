# Command line

<!-- TODO: Replace tool_name and the sample sheet path. Document any pipeline-specific setup or options. -->

## Initialize a project

Initialize a launch directory by copying the pipeline's configuration files into it. By default, the current directory is used:

```sh
tool_name init
```

To use a separate launch directory, pass `--output`:

```sh
tool_name init --output /path/to/project
```

## Run the pipeline

After [loading the Biowulf module](getting-started.md#biowulf) and [preparing your inputs](preparing-files.md), submit a run:

```sh
tool_name run --output /path/to/project --mode slurm --input /path/to/samplesheet.csv
```

`--mode slurm` submits a driver job to Slurm; use `--mode local` to run Nextflow in the current shell. The default output directory is the current directory. For a reusable set of parameters, pass a YAML or JSON file with `-params-file`; Nextflow options such as `-profile` can also be passed through:

```sh
tool_name run --mode slurm --input /path/to/samplesheet.csv \
  -profile test -params-file /path/to/params.yml
```

See [Parameters](params.qmd) for available pipeline options. To run without the CLI, see [Running Nextflow directly](../nextflow.md).

## Cache container images

`tool_name cache` uses the detected cluster's Nextflow profile to prepare workflow container images. Run it where Nextflow and Apptainer or Singularity are available. Initialization is not required.

```sh
tool_name cache --dry-run
tool_name cache
```

`--dry-run` lists image references without pulling them. Otherwise, images already available in the cluster's shared library are reused and missing images are pulled into your writable cache. To choose another cache directory, pass `--sif-cache` to `tool_name cache` and the same path as `--sif_cache` to `tool_name run`.

## Citation

Print the pipeline's BibTeX citation with:

```sh
tool_name cite
```

The top-level `--citation` option also prints the citation.
