---
description: Instructions on how to set up the Codacy Self-hosted integration with Bitbucket Server.
---

# Bitbucket Server

Follow the instructions below to set up the Codacy Self-hosted integration with Bitbucket Server.

## Create a Bitbucket Server application link

To integrate Codacy with Bitbucket Server, you must create an application link on your Bitbucket Server instance:

1.  Create a key pair to sign and validate the requests between Codacy and the Bitbucket Server instance.

    Run the following command to create the key pair using the RSA algorithm in the PKCS#8 format:

    ```bash
    bash <(curl -fsSL https://raw.githubusercontent.com/codacy/chart/master/scripts/generate-bitbucket-server-secrets.sh)
    ```

    Store the keys in a safe place for usage in the next steps and as a backup.

2.  Open `<bitbucket server url>/plugins/servlet/applinks/listApplicationLinks`, where `<bitbucket server url>` is the URL of your Bitbucket Server instance.

3.  Create a new application link with the URL of your Codacy instance.

    !!! important
        **If you're using Bitbucket Server 7.20 or later** you must select the application type **Atlassian product** while creating the new application link.

        This [forces the integration to use OAuth 1.0](https://confluence.atlassian.com/bitbucketserver/link-to-other-applications-1018764620.html#Linktootherapplications-LinktoAtlassianproductsorexternalapplicationsusingOAuth1.0) and is necessary to ensure the compatibility between Codacy and older versions of Bitbucket that only supported OAuth 1.0.

    ![Bitbucket Server application link](images/bitbucket-server-application-link.png)

    If Bitbucket Server may warn you that there was no response from the URL you entered. This is expected, and you can click **Continue** after verifying that the URL is correct.

    ![No response from Codacy instance URL](images/bitbucket-server-no-response.png)

4.  Fill in the fields:

    -   **Application Name:** Name of the application. For example, `Codacy`.
    -   **Application Type:** Select `Generic Application`.

    The remaining fields should be left blank.

    ![Bitbucket Server application link naming](images/bitbucket-server-link-naming.png)

5.  After creating the new application link, click **Edit** to add an incoming authentication.

6.  Fill in the fields of the incoming authentication:

    -   **Consumer Key:** Enter the `consumerKey` generated previously.
    -   **Consumer Name:** Name of the consumer. For example, `Codacy`.
    -   **Public Key:** Enter the `consumerPublicKey` generated previously.

    The remaining fields should be left blank.

    ![Bitbucket Server incoming authentication](images/bitbucket-server-incoming-authentication.png)

## Configure Bitbucket Server on Codacy

After creating the Bitbucket Server application link, you must configure it on Codacy:

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../../index.md#helm-upgrade).

2.  Set `global.bitbucketEnterprise.enabled: "true"` and define the remaining values as described below and with the information obtained when you created the Bitbucket Server application link:

    ```yaml
    bitbucketEnterprise:
      enabled: "true"
      login: "true" # Show login button for Bitbucket Server
      hostname: "bitbucket.example.com" # Hostname of your Bitbucket Server instance
      protocol: "https" # Protocol of your Bitbucket Server instance
      port: 7990 # Port of your Bitbucket Server instance
      consumerKey: "" # Generated when creating the Bitbucket Server application link
      consumerPublicKey: "" # Generated when creating the Bitbucket Server application link
      consumerPrivateKey: "" # Generated when creating the Bitbucket Server application link
      contextPath: "" # Context path of your Bitbucket Server, if configured
    ```

3.  Apply the new configuration by performing a Helm upgrade. To do so execute the command [used to install Codacy](../../index.md#helm-upgrade):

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

After this is done you will be able to use Bitbucket Server to authenticate to Codacy.
