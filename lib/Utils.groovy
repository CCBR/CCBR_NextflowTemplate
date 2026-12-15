import java.nio.file.Files
import java.nio.file.Path

class Utils {
    public static String jobby(Path launchDir) {
        def logFile = launchDir.resolve(System.getenv('NXF_LOG_FILE') ?: '.nextflow.log')
        if (!Files.isRegularFile(logFile)) {
            return "Skipping jobby: Nextflow log not found at ${logFile}"
        }

        try {
            def command = new ProcessBuilder('jobby', logFile.toString(), '--include-completed')
                .directory(launchDir.toFile())
                .inheritIO()
                .start()
            def status = command.waitFor()
            return status == 0 ? null : "jobby exited with status ${status}"
        } catch (IOException e) {
            return "Could not run jobby: ${e.message}"
        }
    }

    // run spooker for the workflow
    public static String spooker(workflow) {
        def pipeline_name = "${workflow.manifest.name.tokenize('/')[-1]}"
        def out = new StringBuilder()
        def err = new StringBuilder()
        def spooker_in_path = check_command_in_path("spooker")
        if (spooker_in_path) {
            try {
                println "Running spooker"
                def spooker_command = "spooker --outdir ${workflow.launchDir} --name ${pipeline_name} --version ${workflow.manifest.version} --path ${workflow.projectDir}"
                def command = spooker_command.execute()
                command.consumeProcessOutput(out, err)
                command.waitFor()
            } catch(IOException e) {
                err = e
            }
            new FileWriter("${workflow.launchDir}/log/spooker.log").with {
                write("${out}\n${err}")
                flush()
            }
        } else {
            err = "spooker not found, skipping"
        }
        return err
    }
    // check whether a command is in the path
    public static Boolean check_command_in_path(cmd) {
        def command_string = "command -V ${cmd}"
        def out = new StringBuilder()
        def err = new StringBuilder()
        try {
            def command = command_string.execute()
            command.consumeProcessOutput(out, err)
            command.waitFor()
        } catch(IOException e) {
            err = e
        }
        return err.length()==0

    }
}
