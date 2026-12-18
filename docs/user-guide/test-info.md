# Test run

<!-- TODO: Replace the CLI name, test data path, and expected result with a small end-to-end example for your pipeline. -->

After loading the [Biowulf module](getting-started.md#biowulf), run the bundled example from your working directory:

```sh
tool_name init
tool_name run --mode slurm --input assets/samplesheet.csv
```

On other platforms, [run Nextflow directly](../nextflow.md) and pass the absolute path to `assets/samplesheet.csv` in your checkout as `--input`.

The template echoes the sample sheet path. See [Expected outputs](output.md) for what it writes.
