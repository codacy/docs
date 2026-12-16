---
description: Set up Codacy to automatically analyze your source code and identify issues as you go, helping you develop software more efficiently with fewer issues down the line. Codacy notifies you of security issues, code coverage, duplication, and complexity in every commit and pull request.
nav_step: 0
---

# Codacy quickstart (5 min)

Codacy is an automated code quality and coverage platform that analyzes your source code and identifies issues as you go, helping your team ship robust software by scanning over 40 programming languages, such as JavaScript, Python, Java, C#, and PHP.

Check out our product demo for an overview of Codacy's main features (recorded on November, 2025):

<div style="position: relative; padding-bottom: 61.224489795918366%; height: 0;"><iframe src="https://www.loom.com/embed/b4dbb1342309493c8e34097e9e797549" title="Codacy quickstart video" frameborder="0" webkitallowfullscreen mozallowfullscreen allowfullscreen style="position: absolute; top: 0; left: 0; width: 100%; height: 100%;"></iframe></div>

By integrating with your Git provider, Codacy keeps track of your team’s work, analyzes relevant commits, highlights problems, suggests improvements, and protects your codebase from unwelcome changes. From organization and repository level to individual files, pull requests, and commits, Codacy monitors the following metrics across your projects:

-   **Issues**: violations of a given rule, standard, convention, or best practice, from inconsistent code formatting to security risks
-   **Complexity**: a measure of the number of execution paths through a program's source code
-   **Duplication**: the amount of duplicated portions of code
-   **Coverage**: the percentage of lines of code covered by automated tests

## Adding your first repository

{% include-markdown "../assets/includes/nav-multistep-quickstart.md" %}

To get started, head to [<span class="skip-vale">codacy.com</span>](https://www.codacy.com/) and click **Start free**. Then, follow these steps:

1.  [Signing up](#signing-up)
1.  [Choosing an organization](#choosing-organization)
1.  [Adding repositories](#adding-repositories)
1.  [Setting up pull request feedback](#pull-request-feedback)

## 1. Signing up {: id="signing-up"}

Sign up with a Git provider such as GitHub, GitLab, or Bitbucket. This links your Codacy user with your Git provider user, making it easier to add repositories to Codacy and invite your teammates.

Codacy will request access to your Git provider during the authorization flow. [Check the permissions that Codacy requires and why](which-permissions-does-codacy-need-from-my-account.md).

## 2. Choosing an organization {: id="choosing-organization"}

Now, you'll need to add or join the organizations that contain your repositories. The organization with the same name as your Git provider username contains your personal repositories. Read more about [organizations on Codacy](../organizations/what-are-organizations.md).

Click **Add** next to an organization to add it to Codacy. On GitHub, if you install the Codacy GitHub app on an organization, Codacy adds the organization when the installation finishes.

!!! note
    If you can't see the organization you're looking for, [follow these troubleshooting instructions](../faq/troubleshooting/why-cant-i-see-my-organization.md).

![Choosing an organization](../organizations/images/organization-add.png)  

When you add an organization, Codacy opens its onboarding, which has two steps: adding repositories and setting up pull request feedback. Only [organization admins](../organizations/roles-and-permissions-for-organizations.md#organization-admin) see the onboarding.

## 3. Adding repositories {: id="adding-repositories"}

Select the repositories that you wish to analyze and click **Continue**. Codacy adds them when you finish the [next step](#pull-request-feedback).

During onboarding, you can add up to 10 repositories: 5 private and 5 public. Private repositories that are already on Codacy count toward the private limit. When you reach a limit, you can't select more repositories of that type. After onboarding, you can [add more repositories](../organizations/managing-repositories.md#adding-a-repository).

Codacy sets up each repository before its first analysis. The setup picks the [tools and code patterns for the repository's stack](../repositories-configure/configuring-code-patterns.md#repository-setup), so the first analysis already shows issues worth fixing. Organizations that you add with **Add** also start with the [Security standard](../organizations/using-coding-standards.md#security-standard).

If a repository is missing from the list, check that Codacy can access it:

-   **GitHub:** the Codacy GitHub app must have access to the repository. Click **Check access** to review the repositories that the app can access.
-   **GitLab:** your GitLab account must have access to the repository. Click **Check access** to open the members of the group.
-   **Bitbucket:** your Bitbucket account must have access to the repository in the workspace. Click **Check your workspace access**.

!!! note
    You can only add repositories on Codacy if you have the [necessary permissions on your Git provider](../organizations/roles-and-permissions-for-organizations.md).

<!-- TODO: add a current screenshot of the Add repositories step, with the repository limit message -->

## 4. Setting up pull request feedback {: id="pull-request-feedback"}

Choose how Codacy shows up on your pull requests, or merge requests on GitLab:

-   **Status checks:** a Codacy check on every pull request, based on your [quality gates](../organizations/using-gate-policies.md). GitHub shows it under **Checks**, GitLab under **Pipeline**, and Bitbucket under **Builds**.
-   **Issue annotations:** comments on the changed lines of the pull request, one per issue. Annotations need status checks on.

On GitHub, you can also turn on:

-   **Pull request summary:** one comment on each pull request with Codacy's results and an AI review.
-   **AI reviewer:** reviews the first version of each pull request. The AI reviewer needs the pull request summary on. See the [plans that include the AI Reviewer](../codacy-ai/codacy-ai.md).

The options start turned on, except the AI reviewer if your plan doesn't include it. Click **Finish setup**. Codacy adds your repositories, saves these options as your organization's [default Git provider integration settings](../organizations/integrations/default-git-provider-integration-settings.md), and opens your organization overview while the first analysis runs. You can change the options later on your organization **Integrations** page.

<!-- TODO: add a current screenshot of the Pull request feedback step -->

When the first analysis is complete, click a repository name to see the [code quality overview of your repository](../repositories/repository-dashboard.md):

![Repository dashboard](../repositories/images/repository-dashboard.png)

**Congratulations, your new repository is ready!** To explore the initial analysis results, [check the **Issues** page](../repositories/issues.md).

## Next steps

The first analysis uses the tools and code patterns that the repository setup picked for your stack. To adapt the analysis to the use cases of your team, see how to [configure your repository](configuring-your-repository.md).
