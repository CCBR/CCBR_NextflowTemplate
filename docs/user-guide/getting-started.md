# Getting started

<!-- TODO: Replace tool_name and confirm the required ccbrpipeliner module version. -->

## Biowulf

On [Biowulf](https://hpc.nih.gov/), TOOL_NAME is available in the `ccbrpipeliner` module.
Start an interactive session and load the module:

```sh
# # ssh into cluster's head node
# ssh -Y $USER@biowulf.nih.gov
sinteractive --mem=2g --cpus-per-task=2 --gres=lscratch:200
module load ccbrpipeliner
tool_name --help
```

Then [prepare your inputs](preparing-files.md) or try the [bundled example](test-data.qmd).

## Other platforms

If you're on another platform or the CLI is not available in the Biowulf module,
[run the pipeline directly with Nextflow](../nextflow.md).
