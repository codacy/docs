# Creating a GitHub App

You must create and correctly set up a [GitHub App](https://docs.github.com/en/developers/apps/getting-started-with-apps/about-apps) to allow Codacy Self-hosted to integrate with GitHub.

To create the GitHub App:

1.  **If you're using GitHub Cloud**, open <https://github.com/settings/apps/new>.

    **If you're using GitHub Enterprise**, open `https://github.example.com/settings/apps/new`, replacing the HTTP protocol and hostname with the correct values for your GitHub Enterprise instance.

2.  Configure the new GitHub App using the values listed on the table below, replacing `https://codacy.example.com` with the correct base URL of your Codacy instance.

    | Field                                   | Value                                                   |
    | --------------------------------------- | ------------------------------------------------------- |
    | GitHub App name                         | Codacy                                                  |
    | Homepage URL                            | `https://codacy.example.com`                            |
    | User authorization callback URL         | Add each URL with **Add Callback URL**.<br/><br/>For GitHub Cloud:<br/>`https://codacy.example.com`<br/>`https://codacy.example.com/login/GithubReadOnly`<br/>`https://codacy.example.com/login/Github`<br/><br/>For GitHub Enterprise:<br/>`https://codacy.example.com`<br/>`https://codacy.example.com/login/GitHubEnterprise`<br/><br/>GitHub rejects the login with "The redirect_uri is not associated with this application" if the URL that Codacy returns to isn't in the list. |
    | Request user authorization (OAuth) during installation | Enabled<br/><br/>Make sure this option is selected to request that the installing user grants access to their identity during the installation of your Codacy GitHub App. |
    | Webhook URL                             | For GitHub Cloud:<br/>`https://codacy.example.com/2.0/events/gh/organization`<br/><br/>For GitHub Enterprise:<br/>`https://codacy.example.com/2.0/events/ghe/organization` |
    | **Repository permissions**              |                                                         |
    | Checks                                  | Read & write                                            |
    | Contents                                | Read only                                               |
    | Issues                                  | Read & write                                            |
    | Metadata                                | Read only                                               |
    | Pull requests                           | Read & write                                            |
    | Webhooks                                | Read & write                                            |
    | Commit statuses                         | Read & write                                            |
    | **Organization permissions**            |                                                         |
    | Members                                 | Read only                                               |
    | Webhooks                                | Read & write                                            |
    | **User permissions**                    |                                                         |
    | Email addresses                         | Read only                                               |
    | **Subscribe to events**                 | Organization<br/>Repository                             |
    | Where can this GitHub App be installed? | Any account                                             |

    <!-- The callback URLs for GitHub Cloud come from a test install (2026-12-11): with only the base URL, GitHub refused the login's redirect_uri $URL/login/GithubReadOnly; adding it fixed the login. The local rig registers the same three (codacy-self-hosted rig/github-app.py). -->
    <!-- TODO: verify: the GitHub Enterprise path comes from the local install, where GitHub Enterprise sign-in sent <codacy>/login/GitHubEnterprise as its redirect_uri. Not yet tested against a real GitHub Enterprise App. -->
    <!-- TODO: verify: the vNext website (codacy-website-sh, apiv2.routes) has /events/gh/organization but no /events/ghe/organization route. Check which URL GitHub Enterprise's organization events reach. -->
    <!-- The permissions and events match Codacy Cloud's GitHub App and the App the local rig creates (codacy-self-hosted rig/github-app.py), which analyze without Administration and Git SSH keys: vNext clones over HTTPS with the App's token, which needs Contents. -->

    Codacy clones your repositories using the GitHub App, which needs the **Contents** permission for that. Without it, Codacy can't analyze private repositories.

3.  Scroll to the bottom of the page, click **Generate a private key**, and save the `.pem` file containing the private key.

4.  Take note of the following information, as you'll need it to configure Codacy:

    -   GitHub App name 
    -   App ID
    -   Client ID
    -   Client secret
    -   Private key (contents of the `.pem` file generated in the previous step)

## Updating the permissions of an existing GitHub App

If you already have a GitHub App for Codacy, for example from an earlier version of Codacy Self-hosted, compare its permissions with the table above. GitHub Apps created for earlier versions don't have the **Contents** permission:

1.  Open the settings of the GitHub App, click **Permissions & events**, and set **Contents** to **Read-only**. Then click **Save changes**.

2.  An owner of each organization where the GitHub App is installed must accept the new permission. On GitHub, open the organization's **Settings**, click **GitHub Apps**, click **Review request** next to the Codacy GitHub App, and click **Accept new permissions**.

Until an owner accepts it, Codacy shows a banner asking to update the permissions of the GitHub App, and doesn't analyze the private repositories of that organization.
