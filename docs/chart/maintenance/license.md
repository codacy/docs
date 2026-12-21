---
description: Some changes to your Codacy plan require that you update your Codacy Self-hosted license with a new one provided by a Codacy representative.
---

# Updating your Codacy license

Some changes to your Codacy plan require that you update your Codacy Self-hosted license with a new one provided by a Codacy representative:

1.  Edit the value of `codacy-api.config.license` in the `values-production.yaml` file that you used to install Codacy:

    ```yaml
    codacy-api:
      config:
        license: <--- insert your Codacy license here --->
    ```

    !!! note "Next version of Codacy Self-hosted, planned for January 2027"
        The license moves to `global.codacy.license`:

        ```yaml
        global:
          codacy:
            license: <--- insert your Codacy license here --->
        ```

2.  Apply the new configuration by performing a Helm upgrade. To do so execute the command [used to install Codacy](../index.md#helm-upgrade):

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

## Checking the expiration date of your Codacy license

To check the expiration date of your Codacy license, do the following:

1.  Click the **Admin** link in the top right-hand corner.

1.  On the **Dashboard** page, search for your organization and click the organization identifier to navigate to its details.

1.  On the **Organization details**, check your **Plan expiry date**.

!!! note "Next version of Codacy Self-hosted, planned for January 2027"
    Click the **Admin** link in the top right-hand corner, open the **License** page, and check the status of your license and the date when analysis stops.

    <!-- TODO: verify: the field names on Admin > License (status, expiry date, the date when analysis stops) once the license page changes for SH-72 are released. -->

## What happens without a valid license {: id="without-a-valid-license"}

From the next version of Codacy Self-hosted, planned for January 2027, Codacy analyzes commits and pull requests only while your license is valid, and during the grace days after it expires. Without a valid license, because it's missing, it's invalid, or its grace days are over:

-   Users can still log in and see their existing results.
-   Codacy doesn't analyze new commits or pull requests, and doesn't run the nightly dependency and container scans. Analyses wait in the queue and run once you add a valid license.
-   Coverage reports are still accepted.
-   Every user sees a message that analysis is paused, and the **License** page on the **Admin** area says why.

<!-- TODO: verify: the banner wording and the results upload refusal once the website and SPA changes for SH-72 are released. -->
