This should include all information about the various run commands provided within the pipeline.

# 3. Running the Pipeline

## 3.1 Pipeline Overview

The Snakemake workflow has a multiple options:

```
Usage: bash ./data/CCBR_Pipeliner/Pipelines/CARLISLE/carlisle -m/--runmode=<RUNMODE> -w/--workdir=<WORKDIR>
1.  RUNMODE: [Type: String] Valid options:
    *) init : initialize workdir
    *) run : run with slurm
    *) reset : DELETE workdir dir and re-init it
    *) dryrun : dry run snakemake to generate DAG
    *) unlock : unlock workdir if locked by snakemake
    *) runlocal : run without submitting to sbatch
    *) testrun: run on cluster with included test dataset
2.  WORKDIR: [Type: String]: Absolute or relative path to the output folder with write permissions.
```

## 3.2 Commands explained

The following explains each of the command options:

- Preparation Commands
  - init (REQUIRED): This must be performed before any Snakemake run (dry, local, cluster) can be performed. This will copy the necessary config, manifest and Snakefiles needed to run the pipeline to the provided output directory.
  - dryrun (OPTIONAL): This is an optional step, to be performed before any Snakemake run (local, cluster). This will check for errors within the pipeline, and ensure that you have read/write access to the files needed to run the full pipeline.
- Processing Commands
  - local: This will run the pipeline on a local node. NOTE: This should only be performed on an interactive node.
  - run: This will submit a master job to the cluster, and subsequent sub-jobs as needed to complete the workflow. An email will be sent when the pipeline begins, if there are any errors, and when it completes.
- Other Commands (All optional)
  - unlock: This will unlock the pipeline if an error caused it to stop in the middle of a run.
  - testrun: This will run a test of the pipeline with test data

To run any of these commands, follow the the syntax:

```
bash ./data/CCBR_Pipeliner/Pipelines/CARLISLE/carlisle --runmode=COMMAND --workdir=/path/to/output/dir
```

## 3.3 Typical Workflow

A typical command workflow, running on the cluster, is as follows:

```
bash ./data/CCBR_Pipeliner/Pipelines/CARLISLE/carlisle --runmode=init --workdir=/path/to/output/dir

bash ./data/CCBR_Pipeliner/Pipelines/CARLISLE/carlisle --runmode=dryrun --workdir=/path/to/output/dir

bash ./data/CCBR_Pipeliner/Pipelines/CARLISLE/carlisle --runmode=run --workdir=/path/to/output/dir
```

## 3.4 Preparing container images

With Nextflow and the container engine on your `PATH` (load the relevant cluster
modules first), run:

```sh
tool_name cache --dry-run
tool_name cache
```

`--dry-run` lists the workflow's unique image references without pulling them.
Without that flag, `cache` uses `nextflow inspect -concretize` to find or pull the
images and prints the local paths reported by Nextflow. It does not require
`tool_name init`.

| Detected site | Default engine | Shared image library                | Writable Nextflow image cache                          |
| ------------- | -------------- | ----------------------------------- | ------------------------------------------------------ |
| Biowulf       | Apptainer      | `/data/CCBR_Pipeliner/SIFs`         | `/data/$USER/nxf_singularity_cache`                    |
| FRCE          | Singularity    | `/mnt/projects/CCBR-Pipelines/SIFs` | `/scratch/cluster_scratch/$USER/nxf_singularity_cache` |
| Other         | Singularity    | Nextflow default                    | Nextflow default                                       |

On Biowulf, `-profile biowulf,singularity` selects Singularity with the same
library and cache. Use `-profile apptainer` to select Apptainer independently
of a site profile.

Nextflow checks the shared image library (`apptainer.libraryDir` or
`singularity.libraryDir`) before its writable image cache. The library only
needs to be readable by users. Images missing from the library go into the
user's Nextflow cache. The engine's internal download cache
(`APPTAINER_CACHEDIR` or `SINGULARITY_CACHEDIR`) is separate and must not point
to the shared library; leave it at the cluster module's per-user default.

To use a different Nextflow image cache, pass `tool_name cache --sif-cache /path/to/cache`
and pass the matching `--sif_cache /path/to/cache` Nextflow parameter when running
the workflow. This does not change library lookup or the engine's internal cache.
Maintainers with write access to the shared library can use `--sif-cache` to
point to that library when updating a deployment. Ensure any new images are
readable by all intended users before making the updated pipeline available.

## Slurm job summary

`tool_name run --mode slurm` returns as soon as it submits the batch job. When
that batch job finishes, the end of its log, `log/slurm_<job_id>.log` in the
launch directory, has a `jobby` summary of every Slurm task recorded in
`.nextflow.log`. The summary runs after Nextflow exits, so tasks that were cancelled because the workflow failed show their
final state. A `jobby` failure does not change the batch job's exit status.

`jobby` is installed with `ccbr_tools` and must be on the batch job's `PATH`.
To regenerate the summary after the run, use
`jobby .nextflow.log --include-completed` from the launch directory, or pass
the log path set by `NXF_LOG_FILE` if you customized it.
