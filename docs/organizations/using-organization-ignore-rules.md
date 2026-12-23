---
description: Ignore files, folders, and globs in every repository of your organization with organization ignore rules, and see how they combine with each repository's own ignore rules and Codacy configuration file.
---

# Using organization ignore rules

Organization ignore rules tell Codacy to skip the same files, folders, or globs in every repository of your organization, including the repositories that you add later. Use them for paths that no repository needs to analyze, such as generated or vendored code, so that you don't have to repeat the same rule in each repository.

[Organization admins and organization managers](roles-and-permissions-for-organizations.md#permissions-by-codacy-role) can add, edit, and delete organization ignore rules. Other members of the organization can see the rules but not change them.

To ignore files in only one repository, add [ignore rules to that repository](../repositories-configure/ignoring-files.md) instead. You can't exempt a repository from an organization rule on the Codacy UI.

## Adding organization ignore rules {: id="adding"}

To add ignore rules to your organization:

1.  Open your organization **Policies** page, tab **Ignore rules**.

1.  Click **Add ignore rule**.

1.  Under **Paths**, enter the file, folder, or glob to ignore, relative to the root of each repository. See [how to write a path](../repositories-configure/ignoring-files.md#path-syntax).

    To add more than one rule at a time, click **Add another path**. You can add up to 10 paths at a time.

1.  Optionally, expand **Advanced options** to:

    -   **Tools:** Select the tools that skip these paths. By default, a rule applies to **All tools**. The tools that you don't select still analyze the files.
    -   **Reason:** Describe why you're ignoring these paths, for example `Generated code`. The reason also appears on the ignore rules of each repository, so the teams that work there know why the rule exists.

1.  Click **Add ignore rule**.

<!-- TODO: screenshot of the Ignore rules tab on the organization Policies page, with a few rules, as an admin. Save as images/organization-ignore-rules.png. Alt text: "The Ignore rules tab on the organization Policies page" -->

Each repository applies the new rules on its next analysis, on every branch. Issues and security findings in the ignored files then close as fixed.

## Editing an organization ignore rule {: id="editing"}

To edit an organization ignore rule:

1.  Open your organization **Policies** page, tab **Ignore rules**.

1.  Click the **⋯** menu on the rule's row and select **Edit**.

1.  Change the path, the tools, or the reason, and click **Save changes**.

    If you change the path, Codacy replaces the rule with a new one, with you as the author.

Each repository applies the change on its next analysis.

## Deleting an organization ignore rule {: id="deleting"}

To delete an organization ignore rule:

1.  Open your organization **Policies** page, tab **Ignore rules**.

1.  Click the **⋯** menu on the rule's row, select **Delete**, and confirm.

Every repository in your organization analyzes the files again from its next analysis and reports their issues, unless something else still ignores them, such as a rule of the repository.

## How organization rules combine with each repository's settings {: id="combining"}

Organization rules add to what each repository already ignores. They don't replace or change the repository's own rules:

-   **Repository ignore rules:** Codacy skips a file if an organization rule or a repository rule ignores it. The repository's **Ignore rules** tab [lists the organization rules](../repositories-configure/ignoring-files.md#organization-rules) that match its files.
-   **Codacy configuration file:** Organization rules also apply to repositories with a `.codacy.yml` or `.codacy.yaml` file, unlike repository ignore rules. The file's `include_paths` can [bring back a file](../repositories-configure/codacy-configuration-file.md#include-files) that an organization rule ignores for all tools, but not one that a rule ignores only for some tools.
-   **Codacy defaults:** The [paths that Codacy ignores by default](../repositories-configure/ignoring-files.md#default-ignored-files) still apply. You don't need to add organization rules for them.

## Limits

Each organization can have up to:

-   **1,000 rules.** Every rule counts toward this limit, whatever its type.
-   **20 regular expressions.** Codacy turns complex globs into regular expressions, and a glob with several alternatives can count more than once. Plain folders, such as `docs/**`, and lists of file extensions, such as `**/*.{ts,tsx}`, don't count toward this limit.

These limits are separate from the [limits of each repository](../repositories-configure/ignoring-files.md#limits). When your organization reaches a limit, Codacy doesn't add the new rule and shows a message. To add more rules, delete the rules that you no longer need, or replace several rules with one folder rule.

## See also

-   [Ignoring files in a repository](../repositories-configure/ignoring-files.md)
-   [Using coding standards](using-coding-standards.md)
-   [Roles and permissions for organizations](roles-and-permissions-for-organizations.md)
