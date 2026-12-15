nextflow.enable.dsl = 2

// Plugins
include { validateParameters; paramsSummaryLog } from 'plugin/nf-schema'


workflow version {
    println "TOOL_NAME ${workflow.manifest.version}"
}

workflow LOG {
    log.info """\
            TOOL_NAME $workflow.manifest.version
            =============
            cmd line     : $workflow.commandLine
            start time   : $workflow.start
            launchDir    : $workflow.launchDir
            input        : ${params.input}
            genome       : ${params.genome}
            """
            .stripIndent()
    log.info paramsSummaryLog(workflow)
}

def isPreview() {
    return workflow.commandLine.tokenize().contains('-preview')
}


process yeet {
    container "${params.containers.base}"

    input:
        env 'INPUT_SAMPLE_SHEET'

    output:
        stdout emit: text
        path 'input.txt', emit: input_path
        tuple val("${task.process}"), val('bash'), eval('echo "$BASH_VERSION"'), topic: versions

    script:
    """
    printf '%s\\n' "\$INPUT_SAMPLE_SHEET" | tee input.txt
    """
}

workflow {
    main:
        LOG()
        validateParameters()

        yeet(params.input)
        yeet.out.text.view()

        ch_versions = channel.topic('versions')
            .unique()
            .map { process_name, tool, version ->
                [process: process_name, tool: tool, version: version]
            }

        workflow.onComplete = {
            if (!workflow.stubRun && !isPreview()) {
                def message = Utils.spooker(workflow)
                if (message) {
                    println message
                }
            }
        }

    publish:
        echoed_input = yeet.out.input_path
        software_versions = ch_versions
}

// Older Nextflow releases can wait for unbound workflow outputs in preview mode.
output {
    echoed_input {
        enabled(!isPreview())
        path 'yeet'
    }
    software_versions {
        enabled(!isPreview())
        index {
            path 'pipeline_info/software_versions.csv'
            header true
        }
    }
}
