## TOOL_NAME development version

### API-breaking changes

- change 1
- example 2

### New features

- new feat 1
- Show the pipeline description and documentation link from `nextflow.config` in CLI help without starting Nextflow. (#112, @kelly-sovacool)
- Add `tool_name cache` to prepare container images for the detected cluster, with options to list images without pulling and override the download destination. (#106, @kelly-sovacool)

### Bug fixes

- description of bug fixed
- Fix `tool_name run` so Nextflow's strict parser can load workflows from symlinked checkouts. (#116, @kelly-sovacool)
- Reuse shared container images on Biowulf and FRCE without writing to the shared library, and use a per-user cache for missing images. (#106, @kelly-sovacool)

## TOOL_NAME v0.1.0

This is the first release of TOOL_NAME 🎉
