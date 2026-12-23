---
description: List of operations that users can perform on Codacy depending on their role on the Git provider, and how to configure repository management permissions.
---

# Roles and permissions for organizations

By default, Codacy assigns each organization member a role corresponding to that member's role on your Git provider. Each Codacy role, from most restrictive (repository read) to most capable (organization admin), corresponds to a set of permissions that determine what each member can do on Codacy.

To update a member's role on Codacy, update that member's role on your Git provider. When next logging in to Codacy, the member is assigned the new role.

Organization admins can also grant additional permissions:

-   To roles, by [configuring repository management permissions](#change-analysis-configuration)
-   To individual members, by [assigning the organization manager role](#managing-the-organization-manager-role)

To find your Codacy role, see the roles for your Git provider:

-   [Permissions for GitHub](#permissions-for-github)
-   [Permissions for GitLab](#permissions-for-gitlab)
-   [Permissions for Bitbucket](#permissions-for-bitbucket)

Then see what that role can do in [Permissions by Codacy role](#permissions-by-codacy-role).

To list and manage the members of your Codacy organization, see the [Managing people](managing-people.md) page.

## Configuring repository management permissions {: id="change-analysis-configuration"}

{% include-markdown "../assets/includes/admin-access-info.md" %}

By default, only users with the Codacy role **repository write** can change analysis configurations.

To change this, open your organization **Settings**, page **Roles and permissions**, and choose the Codacy roles that can perform the following operations on the repositories of your organization:

-   [Configure code patterns](../repositories-configure/configuring-code-patterns.md)
-   [Ignore issues](../repositories/issues.md#ignoring-and-managing-issues)
-   [Ignore files](../repositories-configure/ignoring-files.md)
-   [Reanalyze branches and pull requests](../faq/repositories/how-do-i-reanalyze-my-repository.md)

![Configuring repository management permissions](images/roles-permissions-repo-management.png)

## Managing the organization manager role

{% include-markdown "../assets/includes/admin-access-info.md" %}

To grant an organization member additional organization-level permissions, you can assign that member the organization manager role. This role isn't influenced by a member's Git provider role, and it doesn't change what the member can do on each repository: on repositories, the member keeps the permissions of their Codacy role for that repository.

To review the additional permissions granted by the organization manager role, see [Organization manager](#organization-manager).

!!! note
    Organization managers can access the **Policies** and **Integrations** settings sections of your organization and can therefore impact some repository settings for all repositories of your organization, even repositories that they can't access on the Git provider. However, they can't access the repositories themselves and can only see the repository names.

### Assigning the organization manager role

To assign the organization manager role:

1.  Open your organization **Settings**, page **Roles and permissions**.

1.  In the **Organization managers** area, use the search field to find the relevant organization member and click the member's name.

    !!! note
        You can only assign the organization manager role to [members of your organization](./managing-people.md#joining).

    ![Security and risk management access management](images/roles-permissions-organization-manager-assign.png)

### Revoking the organization manager role

To revoke the organization manager role:

1.  Open your organization **Settings**, page **Roles and permissions**.

1.  In the **Organization managers** area, scroll the list to find the relevant user.

1.  Click the **Revoke role icon** to the right of the user's name and confirm.

## Permissions for GitHub

The following GitHub Cloud and GitHub Enterprise roles map to these Codacy roles:

| GitHub role | Codacy role |
|---|---|
| Outside collaborator<sup>1</sup> | Not supported as a Codacy role |
| Repository read, Repository triage | [Repository read](#repository-read) |
| Repository write, Repository maintain | [Repository write](#repository-write) |
| Repository admin | [Repository admin](#repository-admin) |
| — (assigned directly on Codacy) | [Organization manager](#organization-manager) |
| Organization Owner | [Organization admin](#organization-admin) |

<sup>1</sup>: Outside collaborators aren't supported as members of organizations on Codacy. You can still [add outside collaborators to Codacy](managing-people.md#adding-people) so that Codacy analyzes their commits to private repositories, but they won't be able to join your Codacy organization.

## Permissions for GitLab

The following GitLab Cloud and GitLab Enterprise roles map to these Codacy roles:

| GitLab role | Codacy role |
|---|---|
| External user<sup>1</sup> | Not supported as a Codacy role |
| Project guest, Project reporter | [Repository read](#repository-read) |
| Project developer | [Repository write](#repository-write) |
| Project maintainer, Project owner | [Repository admin](#repository-admin) |
| — (assigned directly on Codacy) | [Organization manager](#organization-manager) |
| Group owner, Administrator | [Organization admin](#organization-admin) |

<sup>1</sup>: External users aren't supported as members of organizations on Codacy. You can still [add external users to Codacy](managing-people.md#adding-people) so that Codacy analyzes their commits to private repositories, but they won't be able to join your Codacy organization.

## Permissions for Bitbucket

The following Bitbucket Cloud and Bitbucket Server roles map to these Codacy roles:

| Bitbucket role | Codacy role |
|---|---|
| Read, Write<sup>1</sup> | [Repository read](#repository-read) |
| — (assigned directly on Codacy) | [Organization manager](#organization-manager) |
| Admin | [Organization admin](#organization-admin) |

Bitbucket has no role that maps to [Repository write](#repository-write) or [Repository admin](#repository-admin).

<sup>1</sup>: Codacy can't distinguish the Bitbucket roles Read and Write because of a limitation on the Bitbucket API.

## Permissions by Codacy role

The table below compares what each Codacy role is allowed to do. These permissions are the same regardless of Git provider—see [Permissions for GitHub](#permissions-for-github), [Permissions for GitLab](#permissions-for-gitlab), or [Permissions for Bitbucket](#permissions-for-bitbucket) to find your Codacy role.

<table>
  <thead>
    <tr>
      <th>Operation</th>
      <th id="repository-read">Repository read</th>
      <th id="repository-write">Repository write</th>
      <th id="repository-admin">Repository admin</th>
      <th id="organization-manager">Organization manager</th>
      <th id="organization-admin">Organization admin</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>Join organization</td><td class="yes">Yes<sup>1</sup></td><td class="yes">Yes<sup>1</sup></td><td class="yes">Yes<sup>1</sup></td><td class="yes">Yes</td><td class="yes">Yes<sup>1</sup></td></tr>
    <tr><td>View and follow private repository</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="maybe">Inherits original permission<sup>5</sup></td><td class="yes">Yes</td></tr>
    <tr><td>Access Security and risk management</td><td class="yes">Yes<sup>2</sup></td><td class="yes">Yes<sup>2</sup></td><td class="yes">Yes<sup>2</sup></td><td class="yes">Yes</td><td class="yes">Yes</td></tr>
    <tr><td>Access AI Risk Hub Overview</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="yes">Yes</td></tr>
    <tr><td>Access AI Risk Hub AI assets and Tools &amp; workflows</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td><td class="yes">Yes</td></tr>
    <tr><td>Ignore issues and files, configure code patterns, reanalyze branches and pull requests</td><td class="maybe"><a href="#change-analysis-configuration">Configurable</a></td><td class="maybe"><a href="#change-analysis-configuration">Configurable</a></td><td class="yes">Yes</td><td class="maybe">Inherits original permission<sup>5</sup></td><td class="yes">Yes</td></tr>
    <tr><td>Upload coverage using an account API token, see the coverage report logs</td><td class="no">No</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="maybe">Inherits original permission<sup>5</sup></td><td class="yes">Yes</td></tr>
    <tr><td>Configure repository Git provider integration settings</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td><td class="maybe">Inherits original permission<sup>5</sup></td><td class="yes">Yes</td></tr>
    <tr><td>Configure repository quality gates and goals</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td><td class="maybe">Inherits original permission<sup>5</sup></td><td class="yes">Yes</td></tr>
    <tr><td>Configure repository to run analysis on a local build server, manage repository API tokens</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td><td class="maybe">Inherits original permission<sup>5</sup></td><td class="yes">Yes</td></tr>
    <tr><td>Add and remove repository</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes<sup>3</sup></td><td class="maybe">Inherits original permission<sup>5</sup></td><td class="yes">Yes</td></tr>
    <tr><td>Manage organization gate policies, coding standards, and ignore rules</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td><td class="yes">Yes</td></tr>
    <tr><td>Configure organization default settings for Git provider integration</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td><td class="yes">Yes</td></tr>
    <tr><td>Obtain audit logs for organization events<sup>4</sup></td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td></tr>
    <tr><td>Add and manage organization webhook endpoints<sup>6</sup></td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td><td class="yes">Yes</td></tr>
    <tr><td>Invite and accept members, modify billing</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td></tr>
    <tr><td>Assign and revoke the organization manager role</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td></tr>
  </tbody>
</table>

<sup>1</sup>: Joining an organization may need an approval depending on your setting for [accepting new people](changing-your-plan-and-billing.md#allowing-new-people-to-join-your-organization).  
<sup>2</sup>: These users can only see security items originating from Codacy repositories that they follow.  
<sup>3</sup>: On GitHub, requires that an organization owner has given the Codacy GitHub App access to the repositories to add or remove.  
<sup>4</sup>: [Audit logs](./audit-logs-for-organizations.md) are available only on [Business plan](https://www.codacy.com/pricing).  
<sup>5</sup>: The organization manager role doesn't grant permissions on repositories. For each repository, organization managers have the same permissions as their Codacy role for that repository (read, write, or admin), which depends on their role on the Git provider. If they can't access a repository on the Git provider, they can't perform these operations on that repository.  
<sup>6</sup>: [Webhooks](./integrations/webhooks.md) are available only on [Business plan](https://www.codacy.com/pricing).

## See also

-   [Managing people](managing-people.md)
-   [Accepting new people to your organization](changing-your-plan-and-billing.md#allowing-new-people-to-join-your-organization)

<!-- vale off -->
<style>
/*Center text in all cells except the first column*/
td:not(:first-child), th:not(:first-child) {
  text-align: center !important;
}

/*Add vertical and horizontal borders between cells*/
th, td {
  border-left: 1px solid var(--md-default-fg-color--lightest);
  border-top: 1px solid var(--md-default-fg-color--lightest);
}
th:nth-child(1), td:nth-child(1) {
  border-left: 0;
}

/*Background for cells marking various operations*/
.yes {
  background-color: var(--docs-success-bg);
}
.no {
  background-color: var(--docs-danger-bg);
}
.maybe {
  background-color: var(--docs-info-bg);
}
</style>
