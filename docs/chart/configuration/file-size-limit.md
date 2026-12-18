---
description: Change the maximum size of the files that Codacy Self-hosted analyzes.
---

# File size limit

By default, Codacy Self-hosted [ignores files larger than 150 KB](../../faq/troubleshooting/why-is-my-file-over-150-kb-missing.md), as Codacy Cloud does. On Codacy Self-hosted you can change the limit, since you decide the resources your instance has.

To change the file size limit:

1.  Edit the value of `global.workerManager.workers.config.analysis.maxFileSizeBytes` in the `values-production.yaml` file that you used to install Codacy:

    ```yaml
    global:
      workerManager:
        workers:
          config:
            analysis:
              maxFileSizeBytes: 150000
    ```

1.  Apply the new configuration by performing a Helm upgrade. To do so execute the command [used to install Codacy](../index.md#helm-upgrade), with the version of Codacy Self-hosted you have installed:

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
