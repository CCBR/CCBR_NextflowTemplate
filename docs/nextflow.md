# Running Nextflow directly

<!-- TODO: Replace TOOL_NAME and tool_name throughout this page. -->

Run `TOOL_NAME` from GitHub without installing the pipeline CLI or running `tool_name init`.

## Other platforms

<!-- TODO: Update the minimum Nextflow version, container profiles, repository, and input example for your pipeline. -->

Install [Nextflow](https://www.nextflow.io/docs/latest/install.html) 25.10.0 or later and either Docker or Apptainer.
With Docker running, launch the workflow from your working directory:

```sh
nextflow run CCBR/TOOL_NAME -profile docker --input samplesheet.csv
```

Use `-profile apptainer` instead if you use Apptainer. Add `-r` followed by a tag, branch, or commit to select a pipeline revision.

## Biowulf without the pipeline CLI

<!-- TODO: Update the repository, profiles, and input example for your pipeline. -->

In the interactive session from [Getting started](user-guide/getting-started.md), load the Nextflow module and select the `biowulf,slurm` profiles:

```sh
module load nextflow
nextflow run CCBR/TOOL_NAME -profile biowulf,slurm --input samplesheet.csv
```

See [Preparing inputs](user-guide/preparing-files.md) and [Parameters](user-guide/params.qmd) for input and configuration options.
