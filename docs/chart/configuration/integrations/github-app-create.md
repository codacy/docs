# Creating a GitHub App

You must create and correctly set up a [GitHub App](https://docs.github.com/en/developers/apps/getting-started-with-apps/about-apps) to allow Codacy Self-hosted to integrate with GitHub.

{% include-markdown "../../../assets/includes/self-hosted-next-version.md" %}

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
    | Webhook URL                             | For GitHub Cloud:<br/>`https://codacy.example.com/api/v3/events/gh/app`<br/><br/>For GitHub Enterprise:<br/>`https://codacy.example.com/api/v3/events/ghe/app` |
    | Webhook secret                          | A random value, for example the output of `openssl rand -hex 32`. Set the same value in Codacy's `webhookSecret` setting, as described for [GitHub Cloud](github-cloud.md) or [GitHub Enterprise](github-enterprise.md). |
    | **Repository permissions**              |                                                         |
    | Checks                                  | Read & write                                            |
    | Contents                                | Read only                                               |
    | Custom properties                       | Read only                                               |
    | Issues                                  | Read & write                                            |
    | Merge queues                            | Read only                                               |
    | Metadata                                | Read only                                               |
    | Pull requests                           | Read & write                                            |
    | Webhooks                                | Read & write                                            |
    | Commit statuses                         | Read & write                                            |
    | **Organization permissions**            |                                                         |
    | Custom properties                       | Read only                                               |
    | Members                                 | Read only                                               |
    | Webhooks                                | Read & write                                            |
    | **User permissions**                    |                                                         |
    | Email addresses                         | Read only                                               |
    | **Subscribe to events**                 | Custom property<br/>Custom property values<br/>Merge group<br/>Organization<br/>Repository |
    | Where can this GitHub App be installed? | Any account                                             |

    <!-- The callback URLs for GitHub Cloud come from a test install (2026-12-11): with only the base URL, GitHub refused the login's redirect_uri $URL/login/GithubReadOnly; adding it fixed the login. The local rig registers the same three (codacy-self-hosted rig/github-app.py). -->
    <!-- TODO: verify: the GitHub Enterprise path comes from the local install, where GitHub Enterprise sign-in sent <codacy>/login/GitHubEnterprise as its redirect_uri. Not yet tested against a real GitHub Enterprise App. -->
    <!-- The webhook URL is the website's GitHub App events endpoint, POST /api/v3/events/{provider}/app (codacy-website-sh swaggerApi/internal.yaml, GithubEventListenerController), for gh and ghe alike. /2.0/events/gh/organization, which 17.x's docs gave, only removes deprecated organization webhooks. Every App event except installation must be signed with webhookSecret, or Codacy refuses it with 400 "Signature not found" (checked on a vNext instance, 2026-12-15). -->
    <!-- The permissions and events match Codacy Cloud's production GitHub App, as installed on a test organization on 2026-12-15 (merge_queues, repository_custom_properties and organization_custom_properties read; events custom_property, custom_property_values, merge_group, organization, repository). vNext clones over HTTPS with the App's token, which needs Contents, and needs neither Administration nor Git SSH keys. -->
    <!-- TODO: verify: the event names as GitHub's App settings show them (Custom property, Custom property values, Merge group). GitHub's webhook docs name the events custom_property, custom_property_values and merge_group, and the permissions "Custom properties" and "Merge queues". -->

    Codacy clones your repositories using the GitHub App, which needs the **Contents** permission for that. Without it, Codacy can't analyze private repositories.

    With **Merge queues** and the **Merge group** event, Codacy reports its status on the commits that a GitHub merge queue tests, so a merge queue that requires Codacy's status can merge.

    Codacy accepts the GitHub App's events only when they're signed with the webhook secret, so set the same secret in the GitHub App and in Codacy.

3.  Scroll to the bottom of the page, click **Generate a private key**, and save the `.pem` file containing the private key.

4.  Take note of the following information, as you'll need it to configure Codacy:

    -   GitHub App name 
    -   App ID
    -   Client ID
    -   Client secret
    -   Private key (contents of the `.pem` file generated in the previous step)

## Updating the permissions of an existing GitHub App

If you already have a GitHub App for Codacy, for example from an earlier version of Codacy Self-hosted, compare it with the table above. GitHub Apps created for earlier versions send their events to a URL that Codacy no longer uses, without a webhook secret, and don't have the **Contents**, **Custom properties** and **Merge queues** permissions:

1.  Open the settings of the GitHub App. Set the **Webhook URL** and the **Webhook secret** as in the table above, and click **Save changes**.

2.  Click **Permissions & events**. Set the repository permissions **Contents**, **Custom properties** and **Merge queues**, and the organization permission **Custom properties**, to **Read-only**. Under **Subscribe to events**, select the events in the table above. Then click **Save changes**.

3.  Set the same webhook secret in Codacy's `webhookSecret` setting, as described for [GitHub Cloud](github-cloud.md) or [GitHub Enterprise](github-enterprise.md), and upgrade Codacy with the new value.

4.  An owner of each organization where the GitHub App is installed must accept the new permissions. On GitHub, open the organization's **Settings**, click **GitHub Apps**, click **Review request** next to the Codacy GitHub App, and click **Accept new permissions**.

Until an owner accepts it, Codacy shows a banner asking to update the permissions of the GitHub App, and doesn't analyze the private repositories of that organization.
