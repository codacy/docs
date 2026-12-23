---
description: Configure the static analysis tools and code patterns that Codacy uses to analyze your repositories to ensure that the analysis results fit your needs.
---

# Configuring code patterns

{% include-markdown "../assets/includes/admin-access-control-info.md" %}

When you add a repository, Codacy [picks the tools and code patterns for its stack](#repository-setup) before the first analysis. You can adapt them to your needs as follows:

-   [Tools and code patterns from the repository setup](#repository-setup)
-   [Configuring tools and code patterns using the Codacy UI](#configuring-tools-and-code-patterns-using-the-codacy-ui)
-   [Auto-configuring your repository](#auto-configuring-your-repository)
-   [Discover code patterns across all tools](#discover-code-patterns-across-all-tools)
-   [Customizing applied coding standards](#using-your-own-tool-configuration-files)
-   [Customizing patterns when following coding standards](#customizing-patterns-following-standards)
-   [Using tool configuration files](#using-your-own-tool-configuration-files)

## Tools and code patterns from the repository setup {: id="repository-setup"}

When you add a repository, Codacy sets it up before the first analysis. The setup detects the languages, frameworks, and libraries in the repository and configures the repository for them, so the first analysis already uses tools and code patterns that fit your stack:

-   It enables the tools that analyze the languages it finds, with Codacy's default code patterns for those languages. Framework-specific patterns are enabled only when the repository depends on the framework. Minor patterns are left out, except Security and Error Prone ones, and so are Medium patterns in the Best Practice, Code Style, Complexity, Documentation, and Unused Code categories.
-   It disables the other enabled tools that it didn't pick. If the setup can't detect the stack or a tool fails to apply, it doesn't disable any tools.
-   If a tool has its own [configuration file](#using-your-own-tool-configuration-files) in the repository, the tool uses that file.
-   It doesn't disable tools that follow a [coding standard](../organizations/using-coding-standards.md) or patterns that a coding standard enables.
-   It adds [ignore rules](ignoring-files.md#repository-setup) for generated code, vendored code, and build output, unless the repository has a [Codacy configuration file](codacy-configuration-file.md).

Codacy doesn't set up repositories that have **Run analysis on your build server** enabled to [run client-side tools](local-analysis/client-side-tools.md).

The setup uses the same stack detection as [`init --auto`](../codacy-analysis-cli/index.md#if-your-repository-isnt-on-codacy) in the Codacy Analysis CLI. After the setup, you can change the tools and code patterns as described on this page.

## Configuring tools and code patterns using the Codacy UI

To configure the tools and code patterns for a repository using the Codacy UI:

1.  Open your repository **Code patterns** page.

    ![Code patterns page](images/code-patterns.png)

1.  Enable or disable the tools that Codacy will use to analyze the repository.

    ![Toggling tools](images/code-patterns-toggle-tools.png)

1.  Select a tool to enable or disable its code patterns. To make it easier to find relevant patterns, use the filters above the pattern list. You can filter by [issue category](../faq/code-analysis/which-metrics-does-codacy-calculate.md#issues), status, severity level, or display only recommended code patterns.

    To see an explanation of the issues that a pattern detects and how to fix them, click the respective dropdown arrow.

    If the tool has its own [ignore rules](ignoring-files.md#specific-tools), **Ignored paths for** the tool lists them above the patterns. Click **Add ignored path** to ignore another path only for that tool.

    !!! tip
        -   To enable a group of code patterns, use the filter to select the relevant group of patterns and click the checkbox in the header of the patterns list.

        -   Codacy displays the tag **New** for one month next to the name of newly added code patterns.

    ![Configuring code patterns](images/code-patterns-configure.png)

1.  Optionally, to take the changes into account immediately, [reanalyze the repository manually](../faq/repositories/how-do-i-reanalyze-my-repository.md). Otherwise, Codacy will use the updated configuration when analyzing new commits and pull requests.

## Auto-configuring your repository {: id="auto-configuring-your-repository"}

Instead of configuring tools and code patterns by hand, you can have an AI agent review your repository and apply the settings for you. The agent applies the same kind of tool and code pattern settings described above — the same settings you could otherwise set through the Codacy UI or a [Codacy configuration file](codacy-configuration-file.md). It also adds [ignore rules](ignoring-files.md) for paths that add noise to the analysis, such as generated code, vendored code, and build output. Auto-configure does not change patterns that come from a [coding standard](../organizations/using-coding-standards.md).

There are two ways to run it.

### Running it from Codacy {: id="running-it-from-codacy"}

{%
    include-markdown "../assets/includes/paid.md"
    start="<!--paid-feature-start-->"
    end="<!--paid-feature-end-->"
%}

1.  On your repository's **Code patterns** page, select **Auto-configure**.

    ![The Code patterns page, with the repository's issue count and the Auto-configure button](images/auto-configure-code-patterns.png)

    ![The Auto-configure button on the Code patterns page](images/auto-configure-button.png)

1.  In the dialog, on the **Run here** tab, select **Run auto-configure**.
1.  Follow the run's status (queued, running, successful, or failed) on this page.
1.  Once the run finishes, the same button reads **Review auto-configuration** — select it to see a summary of what changed. The **Paths** section of the **Changes** tab lists the paths that the run ignored, with the reason for each.

**Notes**

-   You can start at most one run per repository per day.
-   A run takes several minutes. You can leave this page — the results appear here when the run finishes.
-   Your repository's metrics and issue counts may fluctuate while a run is in progress.
-   Codacy limits how many runs happen at the same time, both for the organization and across Codacy, so runs stay fast for everyone. If you start a run while one is already queued or running for the same repository, Codacy queues it instead of starting it immediately.
-   Each run has a fixed amount of time and AI usage it can use, so a run always finishes or fails instead of continuing indefinitely.
-   You can start a new run at any time; it replaces the configuration from the previous run.
-   The agent only has access to the repository's code during that one run. It's immediately discarded when the run ends.
-   A run adds up to 50 ignore rules, with **Auto-configuration** in the **Source and scope** column and the reason `Auto-configuration`. To list them, on the **Ignore rules** tab of the repository **Files** page, click **Source and scope** and select **Auto-configuration**. Rules with the reason `Repository setup` come from the [repository setup](ignoring-files.md#repository-setup). A new run keeps the rules that earlier runs added.
-   If you want Codacy to analyze a path that auto-configuration ignored, delete its rule: on the **Ignore rules** tab, click the **⋯** menu on the rule's row. Codacy analyzes those files again from the next analysis. See [Managing ignore rules](ignoring-files.md#managing-ignore-rules).
-   If your repository has a [Codacy configuration file](ignoring-files.md#ignore-rules-or-configuration-file), the run doesn't add any ignore rules.

### Running it with Codacy Skills {: id="running-it-with-codacy-skills"}

If you'd rather run auto-configuration locally with your own AI agent, use the `configure-codacy` [skill](../codacy-skills/index.md) instead. This option is open-source and isn't limited to paid plans.

1.  [Install the Codacy Skills](../codacy-skills/index.md#install-the-skills).
1.  Open a terminal in your repository's root directory and run the skill:

    ```bash
    claude /configure-codacy
    ```

    The configuration process may take a while.

## Discover code patterns across all tools {: id="discover-code-patterns-across-all-tools"}

To discover code patterns across all tools, click **Discover patterns** at the top of the **Tools** list.

Use the input field to search for patterns by name or description. You can also filter by severity level, issue category, recommended or disabled patterns.

You can also expand your search to include patterns from all tools, even if the tool is not enabled for the repository.

## Customizing applied coding standards {: id="customizing-applied-coding-standards"}

To apply or edit a repository's [coding standards](../organizations/using-coding-standards.md), click **Customize** in the **Following ...** section at the top of the **Code patterns** page.

![Customize applied coding standards](images/code-patterns-cs-customize.png)

Select the coding standards that you want to follow or stop following and click **Apply**.

![Customize applied coding standards](images/code-patterns-cs-customize-modal.png)


## Customizing patterns when following coding standards {: id="customizing-patterns-following-standards"}

Tools and patterns enabled by a coding standard are enforced and cannot be disabled.
You can add extra tools and patterns, if these are not enabled by any applied coding standard.

## Using tool configuration files {: id="using-your-own-tool-configuration-files"}

<!--NOTE
    When adding a new supported tool, make sure that you update the following pages:

    docs/getting-started/supported-languages-and-tools.md
    docs/repositories-configure/local-analysis/client-side-tools.md (if the tool runs client-side)
    docs/security/index.md  (if the tool reports security issues)
    docs/repositories-configure/configuring-code-patterns.md (supported configuration files table, or list of tools that don't support configuration files)
    docs/repositories-configure/codacy-configuration-file.md (list of tool short names to use on the Codacy configuration file)
-->

!!! note
    -   After activating a configuration file for a tool, Codacy uses that configuration file even if you [exclude it from Codacy analysis](ignoring-files.md).

    -   When [using a tool configuration file alongside a coding standard](../organizations/using-coding-standards.md#using-with-tool-configuration), the configuration file controls the code patterns, while the coding standard controls whether the tool is enabled or disabled.

Codacy supports configuration files for several static analysis tools to help you streamline your setup.

To use a configuration file for a static analysis tool:

1.  Push the configuration file to the root of the [default Codacy branch](managing-branches.md).

1.  Open the repository **Code patterns** page, select the tool of interest, and activate the toggle to use a configuration file.

    !!! note
        -   Codacy uses the version of the configuration file **in the branch being analyzed**. For example, if you open a pull request that includes changes to the configuration file, the analysis results take those changes into account.

        -   If Codacy analyzes a branch that doesn't include the configuration file, Codacy reverts to using the code patterns configured for the tool before you selected the option **Configuration file** on the Code patterns page.

        -   For performance reasons, when you update pattern settings using a configuration file, Codacy may display outdated messages for issues identified previously by those patterns.

    ![Using a configuration file](images/code-patterns-config-file.png)

The table below lists the configuration file names that Codacy detects and supports for each tool:

<table>
  <thead>
    <tr>
      <th>Tool name</th>
      <th>Languages</th>
      <th>Files detected</th>
      <th>Other info</th>
    <tr>
  </thead>
  <tbody>
  <tr>
    <td>Ameba</td>
    <td>Crystal</td>
    <td><code>.ameba.yml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Bandit</td>
    <td>Python</td>
    <td><code>bandit.yml</code>, <code>bandit.yaml</code>, <code>.bandit</code>, <code>bandit.toml</code>, <code>bandit.ini</code></td>
    <td>To solve flagged valid Python "assert" statements, create a <code>bandit.yml</code> on the root of the repository containing: <code>skips: \['B101'\]</code></td>
  </tr>
  <tr>
    <td>BiomeJS</td>
    <td>CSS, JavaScript, JSON, TypeScript</td>
    <td><code>biome.json</code>, <code>biome.jsonc</code>, <code>.biome.json</code>, <code>.biome.jsonc</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Brakeman</td>
    <td>Ruby</td>
    <td><code>config/brakeman.yml</code></td>
    <td></td>
  </tr>
    <tr>
    <td>Checkov</td>
    <td>YAML, Terraform, JSON</td>
    <td><code>.checkov.yaml</code>, <code>.checkov.yml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Checkstyle</td>
    <td>Java</td>
    <td><code>checkstyle.xml</code></td>
    <td>Supports configuration file in directories other than root and can search up to 5 directories into the repository.</td>
  </tr>
  <tr>
    <td>CodeNarc</td>
    <td>Groovy</td>
    <td><code>.codenarcrc</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Credo</td>
    <td>Elixir</td>
    <td><code>.credo.exs</code>, <code>config/.credo.exs</code></td>
    <td></td>
  </tr>
  <tr>
    <td>dartanalyzer</td>
    <td>Dart</td>
    <td><code>analysis_options.yml</code></td>
    <td><a href="https://dart.dev/guides/language/analysis-options">Customizing static analysis</a></td>
  </tr>
  <tr>
    <td>detekt</td>
    <td>Kotlin</td>
    <td><code>default-detekt-config.yml</code>, <code>detekt.yml</code></td>
    <td>Supports configuration file in directories other than root and can search up to 5 directories into the repository.</td>
  </tr>
  <tr>
    <td>ESLint v8</td>
    <td>JavaScript, TypeScript</td>
    <td><code>.eslintrc.js</code>, <code>.eslintrc.cjs</code>, <code>.eslintrc.yaml</code>, <code>.eslintrc.yml</code>, <code>.eslintrc.json</code></td>
    <td></td>
  </tr>
  <tr>
    <td>ESLint v9</td>
    <td>JavaScript, TypeScript</td>
    <td><code>eslint.config.js</code>, <code>eslint.config.mjs</code>, <code>eslint.config.cjs</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Hadolint</td>
    <td>Dockerfile</td>
    <td><code>.hadolint.yaml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>markdownlint</td>
    <td>Markdown</td>
    <td><code>.markdownlint.yml</code>, <code>.markdownlint.yaml</code>, <code>.markdownlint.jsonc</code>, <code>.markdownlint.json</code></td>
    <td></td>
  </tr>
    <tr>
    <td>Opengrep</td>
    <td>Apex, C++, C#, Dockerfile, Elixir, GitHub Actions, Go, Java, JavaScript, Kotlin, PHP, Python, Ruby, Rust, Scala, Shell, Swift, Terraform, TypeScript</td>
    <td><code>.semgrep.yaml</code></td>
    <td></td>
  </tr>
    <tr>
    <td>Oxlint</td>
    <td>JavaScript, TypeScript</td>
    <td><code>.oxlintrc.json</code>, <code>.oxlintrc.jsonc</code>, <code>oxlint.config.json</code>, <code>oxlint.config.jsonc</code></td>
    <td></td>
  </tr>
  <tr>
    <td>PHP CS Fixer</td>
    <td>PHP</td>
    <td><code>.php-cs-fixer.dist.php</code>, <code>.php-cs-fixer.php</code></td>
    <td></td>
  </tr>
  <tr>
    <td>PHP_CodeSniffer</td>
    <td>PHP</td>
    <td><code>phpcs.xml</code>, <code>phpcs.xml.dist</code></td>
    <td></td>
  </tr>
  <tr>
    <td>PHP Mess Detector</td>
    <td>PHP</td>
    <td><code>codesize.xml</code>, <code>phpmd.xml</code>, <code>phpmd.xml.dist</code></td>
    <td></td>
  </tr>
  <tr>
    <td>PMD</td>
    <td>Apex, Java, JavaScript, JSP, PL/SQL, XML, Velocity and Visualforce</td>
    <td><code>ruleset.xml</code>, <code>apex-ruleset.xml</code></td>
    <td>Supports configuration file in directories other than root and can search up to 5 directories into the repository.</td>
  </tr>
  <tr>
    <td>Prospector</td>
    <td>Python</td>
    <td><code>.prospector.yml</code>, <code>.prospector.yaml</code>, <code>prospector.yml</code>, <code>prospector.yaml</code>, <code>.landscape.yml</code>, <code>.landscape.yaml</code>, <code>landscape.yml</code>, <code>landscape.yaml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Pylint</td>
    <td>Python</td>
    <td><code>pylintrc</code>, <code>.pylintrc</code></td>
    <td><a href="https://github.com/codacy/codacy-pylint-python3/blob/master/requirements.txt">Plugins</a></td>
  </tr>
  <tr>
    <td>remark-lint</td>
    <td>Markdown</td>
    <td><code>.remarkrc</code>, <code>.remarkrc.json</code>, <code>.remarkrc.yaml</code>, <code>.remarkrc.yml</code>, <code>.remarkrc.js</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Revive</td>
    <td>Go</td>
    <td><code>revive.toml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>RuboCop</td>
    <td>Ruby</td>
    <td><code>.rubocop.yml</code>, <code>.rubocop-codacy.yml</code></td>
    <td>Supports alternative configuration file <code>.rubocop-codacy.yml</code> for Codacy analysis, allowing exclusion of private gems. This prevents analysis issues caused by private gem references, ensuring proper validation by Codacy.</td>
  </tr>
  <tr>
    <td>Ruff</td>
    <td>Python</td>
    <td><code>pyproject.toml, ruff.toml, .ruff.toml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>Scalastyle</td>
    <td>Scala</td>
    <td><code>scalastyle-config.xml</code>, <code>scalastyle_config.xml</code></td>
    <td></td>
  </tr>
    <tr>
    <td>Shellcheck</td>
    <td>Shell</td>
    <td><code>.shellcheckrc</code></td>
    <td></td>
  </tr>
  <tr>
    <td>SonarC#</td>
    <td>C#</td>
    <td><code>SonarLint.xml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>SonarVB</td>
    <td>Visual Basic</td>
    <td><code>SonarLint.xml</code></td>
    <td></td>
  </tr>
 <tr>
    <td>Spectral</td>
    <td>AsyncAPI, OpenAPI</td>
    <td><code>.spectral.yaml</code>, <code>.spectral.yml</code>, <code>.spectral.json</code></td>
    <td></td>
  </tr>
  <tr>
    <td>SpotBugs</td>
    <td>Java, Scala</td>
    <td><code>findbugs.xml</code>, <code>findbugs-includes.xml</code>, <code>findbugs-excludes.xml</code>, <code>spotbugs.xml</code>, <code>spotbugs-includes.xml</code>, <code>spotbugs-excludes.xml</code></td>
    <td>Supports configuration file in directories other than root and can search up to 5 directories into the repository.</td>
  </tr>
    <tr>
    <td>SQLFluff</td>
    <td>SQL</td>
    <td><code>setup.cfg</code>, <code>tox.ini</code>, <code>pep8.ini</code>, <code>.sqlfluff</code>, <code>pyproject.toml</code></td>
    <td>Supports configuration file in directories other than root</td>
  </tr>
  <tr>
    <td>Stylelint</td>
    <td>CSS, LESS, SASS</td>
    <td><code>.stylelintrc</code>, <code>stylelint.config.js</code>, <code>.stylelintrc.json</code>, <code>.stylelintrc.yaml</code>, <code>.stylelintrc.yml</code>, <code>.stylelintrc.js</code></td>
    <td>Supports configuration file in directories other than root and can search up to 5 directories into the repository.</td>
  </tr>
  <tr>
    <td>SwiftLint</td>
    <td>Swift</td>
    <td><code>.swiftlint.yml</code></td>
    <td></td>
  </tr>
  <tr>
    <td>TSQLLint</td>
    <td>Transact-SQL</td>
    <td><code>.tsqllintrc</code></td>
    <td></td>
  </tr>
  </tbody>
</table>

!!! note
    Codacy doesn't support configuration files for the following tools:

    -   Aligncheck
    -   Clang-Tidy
    -   Codacy Scalameta Pro
    -   CoffeeLint
    -   Cppcheck
    -   deadcode
    -   Flawfinder
    -   Gosec
    -   Jackson Linter
    -   Lizard
    -   PSScriptAnalyzer
    -   SQLint
    -   Staticcheck
    -   Trivy
    -   Unity Roslyn Analyzers

## See also

-   [Applying a coding standard across multiple repositories](../organizations/using-coding-standards.md)
-   [How to implement Google JavaScript style guide with Codacy](https://blog.codacy.com/implement-google-javascript-style-guide-with-codacy/)
