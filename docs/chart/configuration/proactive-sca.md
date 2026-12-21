---
description: What Codacy Self-hosted needs so that proactive SCA, the nightly re-scan of your dependencies, keeps finding newly published vulnerabilities.
---

# Proactive SCA

<!-- TODO: verify: proactive SCA and Trivy come with Codacy Self-hosted vNext. At release, update whats-available-on-codacy-self-hosted.md, which still lists Trivy and Security and risk management as Codacy Cloud only. -->

Proactive SCA (software composition analysis) re-scans the dependencies of your repositories every night, so that Codacy reports vulnerabilities published after your last commit. It uses the Trivy tool, as the [Dependencies](../../security/dependencies.md) page describes. This page covers what your Codacy Self-hosted instance needs for those re-scans to keep finding new vulnerabilities.

{% include-markdown "../../assets/includes/self-hosted-next-version.md" %}

## How do the nightly re-scans work? {: id="how-it-works"}

-   **When:** every night at 00:00 UTC, Codacy re-scans the latest commit on the default branch of each repository where proactive SCA applies. You can [change the time](#changing-the-schedule).
-   **Which repositories:** repositories in organizations that have SCA, with the Trivy tool and at least one of its vulnerability patterns enabled. See [Daily re-scan requirements](../../security/dependencies.md#proactive-sca-requirements).
    <!-- TODO: verify: how an organization gets SCA on Codacy Self-hosted. Today only Codacy's admin endpoint switches it on; the plan is the license's features (SH-25). -->
-   **Where the vulnerability data comes from:** Trivy scans offline. The vulnerability database and the list of known malicious packages are inside the `codacy/codacy-trivy` image, and Codacy downloads that image from Docker Hub again before every scan. A re-scan only finds the vulnerabilities that are in the data of the image it ran with.
-   **How the data stays fresh:** several times a day, Codacy updates the data inside the Trivy image of each Codacy Self-hosted release published in the last 6 months. The image keeps its tag, and only the data changes.
    <!-- TODO: verify: needs codacy/codacy-trivy#352 merged, and a release whose chart records codacy.com/trivy-image -->

## What does your instance need? {: id="requirements"}

-   **Access to Docker Hub during analyses.** Your cluster downloads `codacy/codacy-trivy` from Docker Hub before every scan, using the Docker Hub credentials in the `docker-credentials` Secret that you created [when installing Codacy](../index.md#2-installing-codacy). If your nodes can't reach Docker Hub, the re-scans fail.
-   **An upgrade at least every 6 months.** Codacy stops updating a release's Trivy data 6 months after the release. The re-scans keep running after that, but they can't find vulnerabilities published since. [Upgrade Codacy](../maintenance/upgrade.md) before then.
-   **A mirror that follows Docker Hub,** if your cluster pulls images through a registry mirror, a pull-through cache, or an internal registry:
    -   Sync `codacy/codacy-trivy` at the tag your version uses ([find the tag](#finding-the-trivy-image)) from Docker Hub at least once a day.
    -   Allow that tag to be overwritten. If your registry makes tags immutable, exempt this repository.
-   **Image policies that allow the image to change.** The image's digest changes each time Codacy updates the data, several times a day. If you scan or sign images, or pin them by digest, allow `codacy/codacy-trivy` to change under the same tag.

## Which Trivy image does your version use? {: id="finding-the-trivy-image"}

Each Codacy Self-hosted release records its Trivy image in its chart, in the annotation `codacy.com/trivy-image`. To see it, replace `<version>` with your Codacy Self-hosted version:

```bash
helm show chart codacy-stable/codacy --version <version> | grep trivy-image
```

The output names the image and the tag your version uses:

```text
  codacy.com/trivy-image: codacy/codacy-trivy:<tag>
```

<!-- TODO: verify: only charts published by the release pipeline carry the annotation. A chart installed from a Git checkout, as the vNext preview does, has none. -->



## How do you check that the data is fresh? {: id="checking-the-data"}

Run the Trivy image once and read the metadata of its vulnerability database. Replace `<tag>` with the tag [your version uses](#finding-the-trivy-image):

```bash
kubectl run trivy-data-age --namespace codacy --rm -i --restart=Never \
    --image=codacy/codacy-trivy:<tag> \
    --command -- cat /dist/cache/codacy-trivy/db/metadata.json
```

`UpdatedAt` in the output is when the vulnerability database was built. When everything on this page is in place, it's less than a day old.

## Changing the time of the re-scans {: id="changing-the-schedule"}

The re-scans of all repositories are queued at that time and run a few at once, as many as the concurrent nightly scans that your [sizing profile](../requirements.md#scale-as-you-grow) sets. Pick a time when your cluster is quiet.

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../index.md#helm-upgrade), and set the schedule as a cron expression in UTC. For example, for 02:00 UTC:

    ```yaml
    analysis-scheduler:
      config:
        analysisSchedulerService:
          sca:
            schedule: "0 2 * * *"
    ```

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade).

## See also

-   [Dependencies](../../security/dependencies.md), for what proactive SCA reports and how to enable Trivy
-   [Upgrading Codacy](../maintenance/upgrade.md)
-   [System requirements](../requirements.md)
