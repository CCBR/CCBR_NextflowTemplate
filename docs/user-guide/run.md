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

## Slurm job summary

When `tool_name run --mode slurm` finishes, `jobby` prints a summary of the
Slurm tasks recorded in the run's `.nextflow.log`, including completed tasks.
Look for it in `log/slurm_<job_id>.log` in the launch directory. The summary
also runs when the workflow fails, but not during previews, stub runs, or runs
without the `slurm` profile. A `jobby` failure does not change the workflow's
exit status.

`jobby` is installed with `ccbr_tools` and must be on the batch job's `PATH`.
To regenerate the summary after the run, use
`jobby .nextflow.log --include-completed` from the launch directory, or pass
the log path set by `NXF_LOG_FILE` if you customized it.
