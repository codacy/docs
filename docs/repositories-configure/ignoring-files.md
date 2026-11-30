---
description: Ignore files, folders, and globs from the Codacy analysis with ignore rules, choose between ignore rules and a Codacy configuration file, and see the files that Codacy ignores by default.
---

# Ignoring files

{% include-markdown "../assets/includes/admin-access-control-info.md" %}

Ignore generated code, third-party libraries, and other files that aren't relevant to your project, so that Codacy reports issues only on the code your team maintains. To ignore files, add **ignore rules** to your repository: each rule is a file, a folder, or a glob that Codacy skips during analysis. A glob is a path with wildcards, such as `*.min.js`.

Ignore rules apply to every branch of the repository, starting from the next analysis. Issues and security findings in the ignored files close as fixed.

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

You can also ignore a single file from the **Files** page: select the file and click **Ignore file**.

![Ignoring a file](images/ignoring-a-file.png)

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

## Reviewing your ignore rules

The **Ignore rules** tab lists every rule that applies to the repository:

-   **Type:** **File** for a path to one file, or **Glob** for a path with wildcards, including folders such as `docs/**`.
-   **Path:** The file, folder, or glob, with the reason under it.
-   **Tools:** **All tools**, or the tools that the rule applies to.
-   **Matching files:** How many files the rule ignores, counted on the last analysis of the default branch. A new rule shows **Not analyzed yet** until the next analysis. When you select a branch other than the default branch, this column is hidden.
-   **Source:** Who added the rule:
    -   **User:** A member of your organization, with the date and the author's name under it. Rules added before ignore rules existed show **Added before Dec 2026** instead.
    -   **Auto-configuration:** [Auto-configure](configuring-code-patterns.md#auto-configuring-your-repository), when it configured the repository.
    -   **Codacy default:** One of the paths that [Codacy ignores by default](#default-ignored-files). The list shows only the defaults that match files in your repository.

Use **Search paths** and the **Source**, **Type**, and **Tools** filters to find a rule.

A rule with 0 matching files ignores nothing in the current code. Check the path for a typo, or delete the rule if the files no longer exist.

## Editing and deleting ignore rules

To edit an ignore rule, click the **⋯** menu on the rule's row and select **Edit**. You can change the path, the tools, and the reason, and then click **Save changes**. If you change the path, Codacy replaces the rule with a new one, with you as the author and today's date.

To delete an ignore rule, click the **⋯** menu on the rule's row, select **Delete**, and confirm with **Delete rule**. From the next analysis, Codacy analyzes the files again and reports their issues.

You can't edit or delete Codacy defaults. To analyze files that a Codacy default ignores, see [default ignored files](#default-ignored-files).

## Choosing between ignore rules and a Codacy configuration file {: id="ignore-rules-or-configuration-file"}

You can also ignore files with `exclude_paths` in a [Codacy configuration file](codacy-configuration-file.md#ignore-files). A repository uses one or the other, never both: **if your repository has a Codacy configuration file on its default branch, none of its ignore rules apply.** This is true for any `.codacy.yml` or `.codacy.yaml` file, including one that doesn't use `exclude_paths`.

While the repository has a configuration file:

-   Codacy ignores only the files that the configuration file defines.
-   The **Ignore rules** tab shows the banner **Ignores are managed by your configuration file**, and the list is read-only.
-   **Add ignore rule** and **Ignore file** are disabled. To ignore a file, or to analyze it again, commit a change to the configuration file on your default branch.

| | Ignore rules | Codacy configuration file |
|---|---|---|
| How you change them | On the Codacy UI, with no commit | With a commit to your default branch |
| Branches | Apply to every branch | Codacy uses the file on the default branch |
| Change history | Each rule shows its author and date | Versioned and reviewed with your code |
| Ignore files for specific tools | Yes | Yes |
| Analyze files that a Codacy default ignores | No | Yes, with [`include_paths`](codacy-configuration-file.md#include-files) |
| Other settings | None | File extensions per language, and paths to exclude from duplication and complexity |

Use a Codacy configuration file if you need to analyze files that a Codacy default ignores, if you need its other settings, or if you want every change to what Codacy ignores reviewed in a pull request. Otherwise, use ignore rules: you change them on the Codacy UI, without a commit.

To move from a configuration file to ignore rules, copy its `exclude_paths`, delete the configuration file from your default branch, and then add the paths as ignore rules. The file's other settings stop applying too.

## Limits

Each repository can have up to:

-   **5,000 file and folder rules.**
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
