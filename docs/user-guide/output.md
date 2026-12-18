# Expected outputs

<!-- TODO: Replace this list with the results directory, key files, and how to interpret them. -->

The template writes these files under `results/`:

- `yeet/input.txt`: the input sample sheet path.
- `pipeline_info/software_versions.csv`: the processes, tools, and versions reported by the tasks that ran.
- `pipeline_info/`: the Nextflow execution reports, trace, DAG, and provenance files.

Set `--outputDir` to change the results directory and `--publish_dir_mode` to change how Nextflow publishes task files.
