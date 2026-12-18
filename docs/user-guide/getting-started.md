# Getting started

<!-- TODO: Replace tool_name and confirm the required ccbrpipeliner module version. -->

## Biowulf

On [Biowulf](https://hpc.nih.gov/), use the `ccbrpipeliner` module if it includes `tool_name`.
Start an interactive session and load the module:

```sh
sinteractive --mem=2g --cpus-per-task=2 --gres=lscratch:200
module load ccbrpipeliner
tool_name --help
```

Then [prepare your inputs](preparing-files.md) or try the [bundled example](test-info.md).

## Other platforms

If you're on another platform or the CLI is not available in the Biowulf module,
[run the pipeline directly with Nextflow](../nextflow.md).
