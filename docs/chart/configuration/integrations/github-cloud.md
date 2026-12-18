---
description: Instructions on how to set up the Codacy Self-hosted integration with GitHub Cloud.
---

# GitHub Cloud

Follow the instructions below to set up the Codacy Self-hosted integration with GitHub Cloud:

1.  Follow the instructions on [creating a GitHub App](github-app-create.md).

2.  Edit the file `values-production.yaml` that you [used to install Codacy](../../index.md#helm-upgrade).

3.  Set `global.github.enabled: "true"` and define the remaining values as described below using the information obtained when you created the GitHub App:

    ```yaml
    github:
      enabled: "true"
      login: "true" # Show login button for GitHub Cloud
      clientId: "" # Client ID
      clientSecret: "" # Client secret
      webhookSecret: "" # Webhook secret, the same value as in the GitHub App
      app:
        name: "codacy" # GitHub App name
        id: "1234" # App ID
        privateKey: "" # Contents of the .pem file without newlines or the BEGIN/END lines
    ```

4.  Apply the new configuration by performing a Helm upgrade. To do so execute the command [used to install Codacy](../../index.md#helm-upgrade):

    !!! important
        Use the same `--values` files that you installed Codacy with, in the same order. If the command for your version ends with a sizing profile, use the profile you installed with: without it, the upgrade goes back to the chart's default sizes. If it ends with a commented line for `values-microk8s.yaml`, uncomment that line only if you use MicroK8s.

    {% set command %}
    ```bash
    helm upgrade (...options used to install Codacy...) \
                 --version {version} \
                 --values values-production.yaml \
                 {sizing_values}
    ```
    {% endset %}
    {{ self_hosted_tabs(command, indent=4) }}

After this is done you will be able to use GitHub Cloud to authenticate to Codacy.
