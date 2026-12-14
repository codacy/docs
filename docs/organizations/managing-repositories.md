# Managing repositories

Users with the [necessary permissions on your Git provider](roles-and-permissions-for-organizations.md) can **add** repositories to Codacy to start analyzing them. The remaining organization members with access to the added repositories can then **follow** on Codacy the repositories of their interest.

!!! important
    To see your repositories on Codacy, make sure that you have the necessary permissions over the repositories on the Git provider and that Codacy has the necessary permissions to access the repositories.

To see all the repositories that you follow on Codacy, open the page **Repositories** under your organization. Organization admins also see the total number of repositories that have already been [added to the organization](#adding-a-repository).

Across the application, Codacy calculates and displays data for the repositories on this list.

![Repositories list](images/repositories.png)

This page lists the repositories that you follow on Codacy sorted by [last updated date](./reporting/organization-overview.md#last-updated-repositories), and allows you to compare the repositories on the list according to the following metrics:

-   [Grade](../faq/code-analysis/which-metrics-does-codacy-calculate.md#grade)
-   [Issues](../faq/code-analysis/which-metrics-does-codacy-calculate.md#issues)
-   [Complexity](../faq/code-analysis/which-metrics-does-codacy-calculate.md#complexity)
-   [Duplication](../faq/code-analysis/which-metrics-does-codacy-calculate.md#duplication)
-   [Coverage](../faq/code-analysis/which-metrics-does-codacy-calculate.md#code-coverage)

The list also displays error and warning messages for repositories that have issues, such as when there are no committers added to the organization or when Codacy stopped having access to the repository. Hover the mouse cursor over the warning icons or open the repository to see more details.

If you follow many repositories, you can use the search field above the list to <span class="skip-vale">quickly</span> find a specific repository.

## Adding a repository {: id="adding-a-repository"}

{%
    include-markdown "../assets/includes/paid.md"
    start="<!--paid-private-repositories-start-->"
    end="<!--paid-private-repositories-end-->"
%}

Users with the [necessary permissions](roles-and-permissions-for-organizations.md) can add a repository to Codacy to start analyzing it.

!!! note
    When a user adds a new repository to Codacy, all organization admins start following it automatically.

To add new repositories to Codacy:

1.  Click the button **Manage repositories** at the top right-hand corner of the page. This opens a window listing your organization repositories.

1.  Click **Add** next to the repositories you want to add. If you have many repositories, you can use the search field above the list to <span class="skip-vale">quickly</span> find a specific repository.

    ![Adding a repository](images/repositories-add.png)

1.  When you're done, close the window to return to your repositories list.

Although Codacy immediately starts analyzing newly added repositories, they display empty metrics until the first analysis returns results.

Before the first analysis, Codacy sets up each new repository: it enables the tools and code patterns for the repository's stack. Unless the repository has a Codacy configuration file, it also adds ignore rules for files such as generated code, vendored code, and build output. See [tools and code patterns from the repository setup](../repositories-configure/configuring-code-patterns.md#repository-setup) and [ignore rules from the repository setup](../repositories-configure/ignoring-files.md#repository-setup).

![Waiting for first analysis results](images/repositories-analyzing.png)

## Following or unfollowing a repository {: id="follow-unfollow"}

Users with [no permission to add a repository](roles-and-permissions-for-organizations.md) to Codacy, can follow that repository after it has been added to Codacy, and stop following it at any time.

To follow or unfollow repositories on Codacy:

1.  Click the button **Manage repositories** at the top right-hand corner of the page. This opens a window listing your organization repositories.

1.  Click **Follow** or **Unfollow** next to the repositories you want to follow or unfollow. If you have many repositories, you can use the search field above the list to <span class="skip-vale">quickly</span> find a specific repository.

    ![Adding a repository](images/repositories-follow.png)

1.  When you're done, close the window to return to your repositories list.

!!! note
    You automatically **start following** a repository as soon as you access any page from that repository. For example, when you access the repository using a direct link on your Git provider UI.

    Conversely, you automatically **stop following** a repository as soon as you try accessing any page from that repository but you don't have permissions to see that repository anymore.

## Transferring a repository to another organization {: id="transferring-repository"}

On GitHub, when you transfer a repository to a different organization, GitHub only notifies the **destination** organization about the transfer — the original organization doesn't receive any notification. Because of this, Codacy needs some information from both organizations to keep track of the repository.

Codacy automatically removes the repository from its original organization when both of the following organizations are added to Codacy:

-   The **original** organization that the repository is being transferred from. Since the repository is already tracked on Codacy under this organization, this is normally already the case.
-   The **destination** organization that the repository is being transferred to. This is usually the step you need to take: adding the destination organization to Codacy is what installs the Codacy GitHub App there, allowing Codacy to receive the transfer notification.

!!! note
    The destination organization doesn't need a paid plan or any repositories added to Codacy — simply [adding the organization to Codacy](what-are-organizations.md#adding-an-organization) so that the Codacy GitHub App is installed is enough for Codacy to detect the transfer.

    This is commonly used to set up a dedicated "archive" organization on GitHub, to which repositories are transferred when they're decommissioned, so that Codacy automatically cleans them up from their original organization.

    Codacy only removes the repository from its original organization — it doesn't automatically add it to the destination organization on Codacy. If you want to keep analyzing the repository after the transfer, you still need to add it to the destination organization on Codacy yourself.

!!! important
    This is currently supported for **GitHub Cloud** and **GitHub Enterprise Cloud** only. For GitLab and Bitbucket, or if the destination organization isn't added to Codacy, [remove the repository manually](../repositories-configure/removing-your-repository.md).

## Repository archived on GitHub {: id="archived-repository"}

Since July 7, 2026, when you archive a repository on GitHub, Codacy automatically removes that repository from Codacy, as archived repositories are read-only and don't need further code quality analysis.

!!! note
    This only applies to repositories archived on **GitHub Cloud** or **GitHub Enterprise Cloud** — GitLab and Bitbucket aren't affected.

!!! important
    This only applies going forward: repositories that were already archived on GitHub before July 7, 2026 aren't automatically removed. [Remove them manually](../repositories-configure/removing-your-repository.md) if needed.

    If you unarchive a repository after Codacy removes it, Codacy doesn't automatically bring it back — you need to [add it back to Codacy](#adding-a-repository) to resume analyzing it.

## Finding your repositories with Segments {: id="provider-segments"}

Codacy allows you to utilise [**Segments**](segments.md) to categorize and filter repositories more effectively within the Codacy platform.
!!! info "Check out how to [enable and configure **Segments**](segments.md#enabling-segments)"

![Repositories list filter](images/organization-manage-repos-custom-properties.png)


![Repositories list sync](images/organization-manage-repos-custom-properties-sync.png)



## See also
-  [How to setup Segments?](segments.md)
-  [Which metrics does Codacy calculate?](../faq/code-analysis/which-metrics-does-codacy-calculate.md)
-  [How does Codacy support GitHub Enterprise?](../faq/general/how-does-codacy-support-github-enterprise.md)
