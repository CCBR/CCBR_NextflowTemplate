<!-- README.md is generated from README.qmd. Edit the source and run `quarto render README.qmd`. -->

# TOOL_NAME

A starting point for building a CCBR Nextflow pipeline.

<!-- TODO: Replace the title and summary above with your pipeline's name, purpose, and audience. -->

<!-- TODO: replace CCBR/CCBR_NextflowTemplate in these badge links with your OWNER/TOOL_NAME -->

[![build](https://github.com/CCBR/CCBR_NextflowTemplate/actions/workflows/build-nextflow.yml/badge.svg)](https://github.com/CCBR/CCBR_NextflowTemplate/actions/workflows/build-nextflow.yml)
[![docs](https://github.com/CCBR/CCBR_NextflowTemplate/actions/workflows/docs-quarto.yml/badge.svg)](https://github.com/CCBR/CCBR_NextflowTemplate/actions/workflows/docs-quarto.yml)

See the website for detailed information, documentation, and examples:
<https://ccbr.github.io/TOOL_NAME/>

## Using this template

1.  Create a new repository from this template using either of these options:

    - [**The GitHub web interface**](https://github.com/CCBR/CCBR_NextflowTemplate):
      Click “Use this template” and “Create a new repository”, then choose an owner (e.g. CCBR or another organization) and the repository name as the new tool’s name.

    - [**The GitHub command line interface**](https://cli.github.com/):
      Replace `OWNER/TOOL_NAME` with your organization (e.g. CCBR) and the actual tool name.

      ```sh
      gh repo create OWNER/TOOL_NAME \
         --description "One-line description of your tool" \
         --public \
         --template CCBR/CCBR_NextflowTemplate \
         --confirm
      ```

2.  Read and follow the contributing guidelines in `.github/CONTRIBUTING.md`.
    Be sure to [install `pre-commit` and its hooks](https://github.com/CCBR/CCBR_NextflowTemplate/blob/main/.github/CONTRIBUTING.md#use-pre-commit-hooks) before making any commits.

3.  Change all instances of `TOOL_NAME` and `tool_name` throughout the repo with the actual tool name.
    Replace `TOOL_NAME` with the all-caps version (refers to the GitHub repo name)
    and `tool_name` with the lowercase version (refers to the command-line interface). Places include:

    <!--
    grep -irl tool_name . | sort | sed "s|\./||"
    -->

        .github/CONTRIBUTING.md
        .github/ISSUE_TEMPLATE/bug_report.yml
        .github/ISSUE_TEMPLATE/config.yml
        .github/workflows/build.yml
        bin/tool_name
        CHANGELOG.md
        CITATION.cff
        README.qmd
        docs/_overview.qmd
        main.nf
        docs/_quarto.yml
        nextflow.config
        pyproject.toml

4.  Edit `pyproject.toml` and `nextflow.config` with correct metadata for your tool. You will likely need to change:

    - author names and emails
    - dependencies
    - project URLs
    - `manifest.name`, `manifest.description`, and `manifest.homePage` in `nextflow.config`; the CLI uses these fields, so you do not need to edit `src/__main__.py` for this metadata. Use single-line quoted values without interpolation.

5.  Write your nextflow workflow.

    - Where possible, reuse existing modules and subworklows from [CCBR/nf-modules](https://github.com/CCBR/nf-modules)[^1].
      Also consider contributing new modules & subworkflows to that repository!

6.  Write your documentation in `docs/` and enable GitHub Pages.

    - Run `git grep -n TODO -- docs/` to find text and settings to update.
      For complete user guide examples, see the [CHAMPAGNE docs](https://ccbr.github.io/CHAMPAGNE/) and [RENEE docs](https://ccbr.github.io/RENEE_NF/).
    - In settings, go to General \> Pages and select the `gh-pages` branch.
      Quarto will render your site (with [quarto-version-selector](https://github.com/CCBR/quarto-version-selector) for versioned docs) under the `gh-pages` branch, and GitHub Pages will make it available at `https://OWNER.github.io/TOOL_NAME`.

7.  Update the title and summary in `docs/_overview.qmd`, which is shared by the website and README.
    Remove this section from `README.qmd` and run `quarto render README.qmd` to regenerate the GitHub README.

8.  You can look for instances of `TOOL_NAME` in case you missed any with grep:

    ```sh
    grep -ir "TOOL_NAME" .
    ```

    If your repo is not part of CCBR, you will also want to look for instances of “CCBR” and “CCR Collaborative Bioinformatics Resource” and replace them with your organization.

    ```sh
    grep -ir "CCBR\|CCR" .
    ```

For an example of this template in action, see the [CHAMPAGNE](https://github.com/CCBR/CHAMPAGNE) repo.
For a list of all repositories that were created from this template, see
[this GitHub search](https://github.com/search?q=in%3Areadme+sort%3Aupdated+%22CCBR+Nextflow+Template%22&type=repositories).

## Usage

This workflow requires Nextflow 25.10.0 or later.

Install the tool in edit mode:

```sh
pip3 install -e .
```

View CLI options:

```sh
tool_name --help
```

Navigate to your project directory and initialize required config files:

```sh
tool_name init
```

Run the example:

```sh
tool_name run --input assets/samplesheet.csv --mode local
```

See the [output guide](docs/user-guide/output.qmd) for the files written under `results/`.

![dag](assets/dag.png)

## Help & Contributing

<!-- TODO: Update the repository and support links for your pipeline. -->

Come across a **bug**? Open an [issue](https://github.com/CCBR/TOOL_NAME/issues) and include a minimal reproducible example.

Have a **question**? Ask it in [discussions](https://github.com/CCBR/TOOL_NAME/discussions).

Want to **contribute** to this project? Check out the [contributing guidelines](https://github.com/CCBR/TOOL_NAME/blob/main/.github/CONTRIBUTING.md).

## References

This repo was originally generated from the [CCBR Nextflow Template](https://github.com/CCBR/CCBR_NextflowTemplate).
The template takes inspiration from nektool[^2] and the nf-core template.
If you plan to contribute your pipeline to nf-core, don’t use this template – instead follow nf-core’s instructions[^3].

[^1]: See also our reusable modules and subworkflows for CCBR nextflow pipelines: <https://github.com/CCBR/nf-modules>

[^2]: nektool https://github.com/beardymcjohnface/nektool

[^3]: instructions for nf-core pipelines https://nf-co.re/docs/contributing/tutorials/creating_with_nf_core
