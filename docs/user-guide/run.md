# Running the pipeline

<!-- TODO: Replace the CLI name and sample sheet path below. Document supported execution profiles and site-specific setup. -->

After loading the [Biowulf module](getting-started.md#biowulf), initialize the pipeline in your working directory and submit it to Slurm:

```sh
tool_name init
tool_name run --mode slurm --input samplesheet.csv
```

For other platforms, see [Running Nextflow directly](../nextflow.md).
See [Parameters](params.qmd) for how to pass options to Nextflow.

## Cache container images

<!-- TODO: Update the CLI name and cache guidance for your pipeline's supported execution environments. -->

To prepare images before submitting a run, make sure Nextflow and Apptainer or
Singularity are on your `PATH`. You do not need to run `tool_name init` first.

```sh
tool_name cache --dry-run
tool_name cache
```

`--dry-run` lists image references without pulling them. Without it, Nextflow
reuses images from the cluster's shared library when available and pulls missing
images into your writable cache. To use a different cache, pass `--sif-cache`
to `tool_name cache` and `--sif_cache` with the same path to `tool_name run`.
