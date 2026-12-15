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
        **If you're using MicroK8s** you must use the file `values-microk8s.yaml` together with the file `values-production.yaml`.
        
        To do this, uncomment the last line before running the `helm upgrade` command below.

    {% set command %}
    ```bash
    helm upgrade (...options used to install Codacy...) \
                 --version {version} \
                 --values values-production.yaml \
                 # --values values-microk8s.yaml
    ```
    {% endset %}
    {{ self_hosted_tabs(command, indent=4) }}

After this is done you will be able to use GitHub Cloud to authenticate to Codacy.
