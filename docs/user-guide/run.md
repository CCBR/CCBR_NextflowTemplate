# Running the pipeline

<!-- TODO: Replace the CLI name and sample sheet path below. Document supported execution profiles and site-specific setup. -->

After loading the [Biowulf module](getting-started.md#biowulf), initialize the pipeline in your working directory and submit it to Slurm:

```sh
tool_name init
tool_name run --mode slurm --input samplesheet.csv
```

For other platforms, see [Running Nextflow directly](../nextflow.md).
See [Parameters](params.qmd) for how to pass options to Nextflow.
