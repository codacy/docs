---
description: How to turn on container scanning on Codacy Self-hosted, and what your instance needs for the nightly scans of your image SBOMs to run.
---

# Container scanning

<!-- TODO: verify: container scanning comes with Codacy Self-hosted vNext (SH-71). At release, update whats-available-on-codacy-self-hosted.md. -->

Container scanning finds vulnerabilities in your Docker images. You upload an image's SBOM (Software Bill of Materials, the list of packages in the image), and Codacy scans every SBOM you uploaded each night, so that newly published vulnerabilities show up without a new upload. The [Container scanning](../../security/container-scanning.md) page describes the feature and how to choose image tags. This page covers what's different on Codacy Self-hosted.

{% include-markdown "../../assets/includes/self-hosted-next-version.md" %}

Container scanning is off by default.

## How do the nightly scans work? {: id="how-it-works"}

-   **Uploads:** your CI pipeline uploads SBOMs with the Codacy Analysis CLI or the Codacy Cloud CLI, pointed at your instance ([see below](#uploading-from-ci)). You can also upload a file on the **Security and risk management > Container scanning** page.
-   **When:** every night at 01:00 UTC, Codacy scans every image tag the organizations with container scanning have uploaded. You can [change the time](#changing-the-schedule).
-   **How:** for each image tag, Codacy starts a Kubernetes job in Codacy's namespace that runs Trivy on the stored SBOM. The job downloads the SBOM from your object store, scans it, and uploads the report there. Codacy then shows the findings on the **Container scanning** page.
-   **Where the vulnerability data comes from:** the job's image, `codacy/codacy-trivy-container-scan`, contains Trivy's vulnerability database, and Codacy downloads the image from Docker Hub again before every scan. Several times a day, Codacy updates the data inside the image tags that Codacy Self-hosted releases of the last 6 months use. The image keeps its tag, and only the data changes.
    <!-- TODO: verify: needs codacy/codacy-trivy-container-scan#8 merged. -->
-   **Limit:** each organization can hold 1,000 image tags, as on Codacy Cloud.

## Turning on container scanning {: id="turning-it-on"}

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../index.md#helm-upgrade), and add:

    ```yaml
    active-analysis-manager:
      create: true
    analysis-scheduler:
      suspendedCronJobs: []
    ```

    The first setting installs the service that runs the scans. The second one starts the nightly scans. The Helm upgrade stops with an error if you set only the first.

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade).

1.  Check that the service is running:

    ```bash
    kubectl get pods --namespace codacy | grep codacy-active-analysis-manager
    ```

1.  Turn on container scanning for each organization that uses it.
    <!-- TODO: verify: how an organization gets container scanning on Codacy Self-hosted. Today only Codacy's admin endpoint switches it on (_setImageSbomEnabled); the plan is the license's features (SH-25). -->

The **Container scanning** tab appears on the **Security and risk management** page once the service is installed.

## What does your instance need? {: id="requirements"}

-   **Access to Docker Hub during the scans.** Your cluster downloads `codacy/codacy-trivy-container-scan` from Docker Hub before every scan, with the Docker Hub credentials in the `docker-credentials` Secret that you created [when installing Codacy](../index.md#2-installing-codacy).
-   **Access to your object store from the scan jobs.** The jobs download the SBOM and upload the report with temporary links to your object store.
    -   The chart's own object store works without changes: Codacy adds the network rule the jobs need.
    -   If you use your own object store on a private address, allow the scan jobs to reach it. The jobs carry the label `internet-access-only: "true"`, and a network policy keeps them away from private addresses. Add a policy like this one, with your object store's address and port:

        ```yaml
        apiVersion: networking.k8s.io/v1
        kind: NetworkPolicy
        metadata:
          name: container-scan-object-store
          namespace: codacy
        spec:
          podSelector:
            matchLabels:
              internet-access-only: "true"
          policyTypes:
            - Egress
          egress:
            - to:
                - ipBlock:
                    cidr: 10.0.0.15/32
              ports:
                - protocol: TCP
                  port: 9000
        ```

-   **An upgrade at least every 6 months.** Codacy stops updating the data of a release's scan image 6 months after the release. When the data inside the image is more than 2 days old, each scan downloads a fresh vulnerability database from the internet instead, and without internet access the scans fail. [Upgrade Codacy](../maintenance/upgrade.md) before then.
    <!-- TODO: verify: which hosts Trivy 0.74 downloads the database from (mirror.gcr.io, ghcr.io), for firewall rules. -->
-   **A mirror that follows Docker Hub,** if your cluster pulls images through a registry mirror, a pull-through cache, or an internal registry:
    -   Sync `codacy/codacy-trivy-container-scan` at the tag your version uses from Docker Hub at least once a day, and allow that tag to be overwritten.
    -   Point the scan jobs at your registry. The jobs use `<registry>/codacy/codacy-trivy-container-scan:<tag>`:

        ```yaml
        active-analysis-manager:
          config:
            activeAnalysisExecutor:
              containerScan:
                ecrUrl: registry.example.com
        ```

    After a nightly scan, this lists the image the jobs used:

    ```bash
    kubectl get jobs --namespace codacy \
        -o jsonpath='{range .items[*]}{.spec.template.spec.containers[0].image}{"\n"}{end}' \
        | grep trivy-container-scan | sort -u
    ```

    <!-- TODO: verify: a better place to publish the scan image tag each release uses, like codacy.com/trivy-image for proactive SCA. -->

## Uploading SBOMs from your CI pipeline {: id="uploading-from-ci"}

The [Codacy Analysis CLI](../../codacy-analysis-cli/index.md) and the [Codacy Cloud CLI](../../codacy-cloud-cli/index.md) work with Codacy Self-hosted as they are. They send to Codacy Cloud unless the environment variable `CODACY_API_BASE_URL` names your instance, so set it next to your [account API token](../../codacy-api/api-tokens.md#account-api-tokens), with your Codacy address.

To generate the SBOM of an image you built and upload it in one step, use the Analysis CLI's `upload-sbom`:

```bash
export CODACY_API_BASE_URL=https://codacy.example.com
export CODACY_API_TOKEN="<your account API token>"

codacy-analysis upload-sbom "${IMAGE_NAME}:${IMAGE_VERSION}" \
  -p gh \
  -o "${ORGANIZATION_NAME}" \
  -r "${REPOSITORY_NAME}" \
  -e production \
  --tag prod
```

`-r` links the image to a repository that's already on your Codacy instance. Leave it out if the image doesn't belong to one: an unknown repository makes the upload fail.

If your pipeline already produces an SBOM in CycloneDX or SPDX format, upload that file with the Cloud CLI instead:

```bash
export CODACY_API_BASE_URL=https://codacy.example.com
export CODACY_API_TOKEN="<your account API token>"

codacy image gh "${ORGANIZATION_NAME}" "${IMAGE_NAME}" \
  --tag prod \
  --upload "${SBOM_FILE}"
```

The setup on the **Container scanning** page shows these commands with your instance's address. For choosing the tag, see [How tagging affects your findings](../../security/container-scanning.md#how-tagging-affects-your-findings).

<!-- TODO: verify: once the Analysis CLI's --codacy-api-base-url flag is released (codacy/analysis-cli PR), mention it as an alternative to the environment variable. -->

<!-- TODO: verify: the Cloud CLI version that accepts the Self-hosted address for `image --upload` (1.18.0 tested). -->


<!-- TODO: verify: the setup page shows CODACY_API_BASE_URL once codacy-sh/codacy-spa-sh#26 is in the release. -->

## Changing the time of the scans {: id="changing-the-schedule"}

All scans start at the same time, so pick a time when your cluster is quiet.

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../index.md#helm-upgrade), and set the schedule as a cron expression in UTC. For example, for 03:00 UTC:

    ```yaml
    analysis-scheduler:
      config:
        analysisSchedulerService:
          containerScanning:
            schedule: "0 3 * * *"
    ```

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade).

## See also

-   [Container scanning](../../security/container-scanning.md), for how to use the feature
-   [Proactive SCA](proactive-sca.md), the nightly re-scans of your repositories' dependencies
-   [Upgrading Codacy](../maintenance/upgrade.md)
