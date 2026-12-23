---
description: Ignore files, folders, and globs from the Codacy analysis with ignore rules, choose between ignore rules and a Codacy configuration file, and see the files that Codacy ignores by default.
---

# Ignoring files

{% include-markdown "../assets/includes/admin-access-control-info.md" %}

Ignore generated code, third-party libraries, and other files that aren't relevant to your project, so that Codacy reports issues only on the code your team maintains. To ignore files, add **ignore rules** to your repository: each rule is a file, a folder, or a glob that Codacy skips during analysis. A glob is a path with wildcards, such as `*.min.js`.

Ignore rules apply to every branch of the repository, starting from the next analysis. Issues and security findings in the ignored files close as fixed.

To ignore the same paths in every repository of your organization, use [organization ignore rules](../organizations/using-organization-ignore-rules.md).

## Adding ignore rules

To add ignore rules to a repository:

1.  Open your repository **Files** page and select the **Ignore rules** tab.

1.  Click **Add ignore rule**.

1.  Under **Paths**, enter the file, folder, or glob to ignore. See [how to write a path](#path-syntax).

    To add more than one rule at a time, click **Add another path**. You can add up to 10 paths at a time.

1.  Optionally, expand **Advanced options** to:

    -   **Tools:** Select the tools that skip these paths. By default, a rule applies to **All tools**. See [ignoring files for specific tools](#specific-tools).
    -   **Reason:** Describe why you're ignoring these paths, for example `Generated code`. The reason appears under the path on the list of ignore rules, so your team knows why the rule exists.

1.  Click **Add ignore rule**.

![The Ignore rules tab on the Files page](images/ignored-files.png)

You can also ignore files from where you find them. Each of these opens the **Add ignore rules** dialog with the paths filled in:

-   On the **Files** page, select files and folders and click **Ignore selected**. A folder becomes a rule for everything in it, such as `docs/**`.
-   On a file page, click **Ignore file**.
-   On the **Issues** page, open the **⋯** menu of an issue and select **Ignore file**.

![The Add ignore rules dialog with the path of the file filled in](images/ignoring-a-file.png)

## Writing a path {: id="path-syntax"}

Paths are relative to the root of your repository and use `/` to separate folders. They use the same glob syntax as [`exclude_paths` in a Codacy configuration file](codacy-configuration-file.md#syntax-for-ignoring-files):

| Path            | Ignored files                                             |
| --------------- | --------------------------------------------------------- |
| `docs/**`       | The folder `docs` and everything in it, including nested folders |
| `docs/*`        | Only the files directly in the folder `docs`              |
| `*.min.js`      | All files ending in `.min.js`, in any folder              |
| `docs/index.md` | The file `docs/index.md`                                  |

To ignore a folder, end the path with `/**`, not with `/`. Codacy doesn't accept:

-   Paths that start with `!`. Add rules only for the paths that you want to ignore. To analyze files that a Codacy default ignores, see [default ignored files](#default-ignored-files).
-   Paths that use `\` to separate folders.
-   Paths that match every file in the repository, such as `**`.

!!! note
    -   You can also ignore files using your own [tool configuration files](configuring-code-patterns.md#using-your-own-tool-configuration-files), although this depends on the option being supported by each tool.

    -   {% include-markdown "../assets/includes/coverage-ignore.md" %}

## Ignoring files for specific tools {: id="specific-tools"}

By default, an ignore rule applies to all tools. To ignore a path only for some tools, select those tools under **Advanced options** › **Tools** when you add the rule, or under **Tools** when you edit it. The tools that you don't select still analyze the files.

For example, ignore `tests/**` only for the tools that report issues you don't fix in test code, and keep analyzing your tests for security issues with the other tools.

The **Tools** column on the list of ignore rules shows which tools each rule applies to.

You can also see and add the rules for one tool on the [Code patterns page](configuring-code-patterns.md). Select a tool to see **Ignored paths for** that tool, which lists the rules that apply only to some tools and include it. Codacy shows this list only when the tool has at least one of these rules. Rules for all tools also apply, but aren't on this list. Click **Add ignored path** to open the **Add ignore rules** dialog with that tool already selected, or **Manage ignore rules** to open the **Ignore rules** tab.

## Managing ignore rules

The **Matching files** column shows how many files each rule ignores, counted on the last analysis of the default branch. A new rule shows **Not analyzed yet** until the next analysis. A rule with 0 matching files ignores nothing: check the path for a typo, or delete the rule.

To edit or delete a rule, click the **⋯** menu on its row. If you change a rule's path, Codacy replaces the rule with a new one, with you as the author. When you delete a rule, Codacy analyzes its files again from the next analysis and reports their issues.

To delete several rules at once, select the checkboxes next to them and click **Delete N rules**.

The list also shows the [paths that Codacy ignores by default](#default-ignored-files) that match files in your repository. You can't select, edit, or delete them.

## Organization rules on the list {: id="organization-rules"}

Your organization can have [ignore rules that apply to every repository](../organizations/using-organization-ignore-rules.md). The **Ignore rules** tab lists them after the repository's own rules, with **Organization** in the **Source and scope** column. To list only these rules and the Codacy defaults, click **Source and scope** and select **Organization**.

<!-- TODO: screenshot of the Ignore rules tab on the repository Files page, with repository and organization rules. Save as images/ignore-rules-organization.png. Alt text: "Repository and organization rules on the Ignore rules tab of the Files page" -->

You can't select, edit, or delete organization rules from a repository. To see them all, click the link icon on the rule's row, which opens your organization's ignore rules. Organization admins and organization managers can change them there.

-   **You don't see an organization rule:** The list hides organization rules that match no files in the repository. A new organization rule shows **Not analyzed yet** until the next analysis.
-   **Codacy doesn't add your rule:** If an organization rule already ignores the path for the same tools, Codacy doesn't add the repository rule and shows a message with the path.
-   **A file is still ignored after you delete its rule:** An organization rule can ignore the same file. Codacy shows a message with the path of that organization rule.

To analyze a file that an organization rule ignores, ask an organization admin or organization manager to edit or delete the rule, which affects every repository. If the rule applies to all tools, you can instead bring the file back in one repository with [`include_paths`](codacy-configuration-file.md#include-files) in a Codacy configuration file. The [repository's own ignore rules then stop applying](#ignore-rules-or-configuration-file).

## Ignore rules from the repository setup {: id="repository-setup"}

When you add a repository, Codacy sets it up before the first analysis. The setup adds ignore rules for files that Codacy doesn't already [ignore by default](#default-ignored-files), such as generated code, vendored code, and build output. These rules show **Auto-configuration** in the **Source and scope** column, with the reason `Repository setup`.

-   Rules for test folders apply only to the tools that skip tests by default, such as Lizard. The other tools still analyze your tests. See [ignoring files for specific tools](#specific-tools).
-   The setup doesn't add rules for test fixtures.
-   If your repository has a [Codacy configuration file](#ignore-rules-or-configuration-file), the setup doesn't add any rules.

To list these rules, on the **Ignore rules** tab, click **Source and scope** and select **Auto-configuration**. You can [edit or delete them](#managing-ignore-rules) like any other rule.

## Choosing between ignore rules and a Codacy configuration file {: id="ignore-rules-or-configuration-file"}

You can also ignore files with `exclude_paths` in a [Codacy configuration file](codacy-configuration-file.md#ignore-files). **If your repository has a `.codacy.yml` or `.codacy.yaml` file on its default branch, none of the repository's own ignore rules apply,** even if the file doesn't use `exclude_paths`. The **Ignore rules** tab becomes read-only, and you ignore files by committing changes to the configuration file.

[Organization ignore rules](../organizations/using-organization-ignore-rules.md) and the [Codacy defaults](#default-ignored-files) still apply to repositories with a configuration file.

Use a configuration file if you need to analyze files that a Codacy default ignores, with [`include_paths`](codacy-configuration-file.md#include-files), if you use it for other settings, or if you want changes to what Codacy ignores reviewed in pull requests. Otherwise, use ignore rules: you manage them on the Codacy UI, without a commit, and they apply to every branch.

To move to ignore rules, delete the configuration file from your default branch and then add its `exclude_paths` as ignore rules. The file's other settings stop applying too.

## Limits

Each repository can have up to the following, not counting [organization rules](../organizations/using-organization-ignore-rules.md#limits), which have their own limits:

-   **5,000 rules.** Every rule counts toward this limit, whatever its type.
-   **A limited number of globs.** Plain folders, such as `docs/**`, and lists of file extensions, such as `**/*.{ts,tsx}`, don't count toward this limit. A glob with several alternatives can count more than once.

When a repository reaches a limit, Codacy doesn't add the new rule and shows a message that names the limit. To add more rules, delete the rules that you no longer need, starting with the ones with 0 matching files, or replace several rules with one folder rule. For example, one rule `src/generated/**` replaces a rule for each file in that folder.

## Default ignored files

By default, Codacy ignores all the files that match the regular expressions below. If you need to analyze files that match these regular expressions, use a Codacy configuration file to [define a custom list of file paths to include](./codacy-configuration-file.md#include-files).

```text
.*[\.-]min\.css
.*[\.-]min\.js
.*node_modules/.*
.*bower_components/.*
.*vendor/.*
.*third[_-]?[Pp]arty/.*
.*samples?/.*
.*releases?/.*
.*builds?/.*
.*dist/.*
.*external/.*
.*libs/.*
.*d3\.js
.*angular(-resource|)?\.js
.*select2(-resource|)?\.js
.*-ace\.js
.*typeahead\.js
.*jquery-ui\.js
.*reveal\.js
.*three\.js
.*chart\.js
.*jquery\.js
.*underscore\.js
.*lodash\.js
.*bootstrap\.js
.*bootstrap\.css
.*font-awesome\.css
.*\.[Dd]esigner\.cs
```
