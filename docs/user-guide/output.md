# Workflow outputs

The example workflow writes these files under `results/` in the launch directory:

- `yeet/input.txt`: the input samplesheet path, which is also printed in the run log.
- `pipeline_info/software_versions.csv`: one row per distinct process, tool, and version reported by the tasks that ran.
- `pipeline_info/`: the existing execution reports, trace, DAG, and provenance files.

Set `--outputDir` to change the results directory and `--publish_dir_mode` to
change how task files are published (for example, `copy` instead of the default `link`).
When setting these parameters in a separate `-c` config, also set
`outputDir = params.outputDir` and `workflow.output.mode = params.publish_dir_mode`
after the `params` block, as in `conf/ci_stub.config`.
The bundled test configuration publishes to `results/test/` whether loaded
with `-profile test` or `-c conf/test.config`.

## Defining outputs in a pipeline

Assign the channels you want to publish in the entry workflow's `publish:`
section and define their destinations in the top-level `output` block. Files
emitted by processes are not published automatically.

To include a tool version in the report, have its process send a tuple of
`(process name, tool name, version)` to `topic: versions`. The entry workflow
collects these tuples from `channel.topic('versions')`, so subworkflows do not
need to pass them through as explicit outputs.

## Documenting your pipeline's outputs

Replace these examples with the directory layout and file types users should
expect from your pipeline. For example:

The following directories are created under the WORKDIR/results directory:

- alignment_stats: this directory include information on the alignment of each sample
- peaks: this directory contains a sub-directory that relates to the quality threshold used.
  - quality threshold
    - contrasts: this directory includes the contrasts for each line listed in the contrast manifest
    - peak_caller: this directory includes all peak calls from each peak_caller (SEACR, MACS2, GOPEAKS) for each sample
      - annotation
        - go_enrichment: this directory includes gene set enrichment pathway predictions
        - homer: this directory includes the annotation output from HOMER
        - rose: this directory includes the annotation output from ROSE

```
├── alignment_stats
├── bam
├── peaks
│   ├── 0.05
│   │   ├── contrasts
│   │   │   ├── contrast_id1.dedup_status
│   │   │   └── contrast_id2.dedup_status
│   │   ├── gopeaks
│   │   │   ├── annotation
│   │   │   │   ├── go_enrichment
│   │   │   │   │   ├── contrast_id1.dedup_status.go_enrichment_tables
│   │   │   │   │   └── contrast_id2.dedup_status.go_enrichment_html_report
│   │   │   │   ├── homer
│   │   │   │   │   ├── replicate_id1_vs_control_id.dedup_status.gopeaks_broad.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   │   ├── replicate_id1_vs_control_id.dedup_status.gopeaks_narrow.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   │   ├── replicate_id2_vs_control_id.dedup_status.gopeaks_broad.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   │   ├── replicate_id2_vs_control_id.dedup_status.gopeaks_narrow.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   └── rose
│   │   │   │       ├── replicate_id1_vs_control_id.dedup_status.gopeaks_broad.12500
│   │   │   │       ├── replicate_id1_vs_control_id.dedup_status.gopeaks_narrow.12500
│   │   │   │       ├── replicate_id2_vs_control_id.dedup_status.dedup.gopeaks_broad.12500
│   │   │   │       ├── replicate_id2_vs_control_id.dedup_status.dedup.gopeaks_narrow.12500
│   │   │   └── peak_output
│   │   ├── macs2
│   │   │   ├── annotation
│   │   │   │   ├── go_enrichment
│   │   │   │   │   ├── contrast_id1.dedup_status.go_enrichment_tables
│   │   │   │   │   └── contrast_id2.dedup_status.go_enrichment_html_report
│   │   │   │   ├── homer
│   │   │   │   │   ├── replicate_id1_vs_control_id.dedup_status.macs2_narrow.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   │   ├── replicate_id1_vs_control_id.dedup_status.macs2_broad.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   │   ├── replicate_id2_vs_control_id.dedup_status.macs2_narrow.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   │   ├── replicate_id2_vs_control_id.dedup_status.macs2_broad.motifs
│   │   │   │   │   │   ├── homerResults
│   │   │   │   │   │   └── knownResults
│   │   │   │   └── rose
│   │   │   │       ├── replicate_id1_vs_control_id.dedup_status.macs2_broad.12500
│   │   │   │       ├── replicate_id1_vs_control_id.dedup_status.macs2_narrow.12500
│   │   │   │       ├── replicate_id2_vs_control_id.dedup_status.macs2_broad.12500
│   │   │   │       ├── replicate_id2_vs_control_id.dedup_status.macs2_narrow.12500
│   │   │   └── peak_output
```
