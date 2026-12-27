---
description: How to turn on DAST (app scanning) on Codacy Self-hosted, how Codacy protects your targets' credentials, and which apps the scans can reach.
---

# DAST

<!-- TODO: verify: DAST comes with Codacy Self-hosted vNext (Linear SH-22). At release, update whats-available-on-codacy-self-hosted.md. -->

DAST (Dynamic Application Security Testing, or app scanning) finds vulnerabilities in your running web apps and APIs. You add an app as a target, and Codacy scans it with [ZAP](https://www.zaproxy.org/). The [App scanning](../../security/app-scanning.md) page describes the feature and how to add targets. This page covers what's different on Codacy Self-hosted.

{% include-markdown "../../assets/includes/self-hosted-next-version.md" %}

DAST is off by default.

!!! important
    A scan sends attacks to the target, the way an attacker would. Only scan apps that you're allowed to test, and prefer a test or staging copy of your app to production.

## How do the scans work? {: id="how-it-works"}

-   **Who can use it:** the organizations whose Codacy Self-hosted license includes DAST. Without it, the **App scanning** tab shows how to get it, and Codacy refuses to add or delete targets and to start scans. Codacy also refuses them while the license is missing, invalid, or expired.
-   **How:** for each scan, Codacy starts a Kubernetes job in Codacy's namespace that runs ZAP against the target. The job downloads its configuration from your object store, scans the target, and uploads the report there. Codacy then shows the findings on the **Security and risk management** pages.
-   **How many targets:** each organization can have up to 6 targets, as on Codacy Cloud.
    <!-- TODO: verify: how a Codacy Self-hosted administrator raises an organization's limit. The admin page hides the DAST controls on Self-hosted; only POST /admin/organization/<id>/_setDastTargetsLimit changes it (Linear SH-22). -->
-   **How many at once:** at most 5 scans run at the same time on your instance, from one organization or several. More scans wait for their turn.

## Turning on DAST {: id="turning-it-on"}

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../index.md#helm-upgrade), and add:

    ```yaml
    active-analysis-manager:
      create: true
      dast:
        enabled: true
    analysis-scheduler:
      suspendedCronJobs: []
    ```

    `create: true` installs the service that runs the scans, which also runs [container scanning](container-scanning.md). That service needs the nightly scans of `analysis-scheduler` started, so the Helm upgrade stops with an error without the last setting. `dast.enabled: true` turns on DAST.

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade).

1.  Check that the service is running:

    ```bash
    kubectl get pods --namespace codacy | grep codacy-active-analysis-manager
    ```

The **App scanning** tab appears on the **Security and risk management** page once DAST is on.

## How does Codacy protect your targets' credentials? {: id="credentials"}

When a target needs to sign in, you give Codacy its login form's username and password, or the headers that authenticate API requests. Codacy encrypts them before storing them, and decrypts them only to pass them to the scan job.

The encryption key comes from your Codacy configuration:

-   **By default, Codacy derives the key from `global.play.cryptoSecret`,** which you set when you installed Codacy. You don't need to do anything else, but keep `cryptoSecret` unchanged across upgrades, as you already must.
-   **To use your own key instead,** set it as the base64 encoding of 32 random bytes. Generate one with `openssl rand -base64 32`, and add it to the values file with your other secrets:

    ```yaml
    active-analysis-manager:
      dast:
        encryptionKey: "<the generated key>"
    ```

Keep a copy of the key, or of `cryptoSecret` if you use the default, with your other backups. **If the key changes, Codacy can't decrypt the stored credentials:** the scans of targets that sign in fail with the [**Auth failed**](../../security/app-scanning.md#why-did-authentication-fail) label and the reason "Could not decrypt the target's credentials", until you delete those targets and add them again with their credentials.

## Which apps can the scans reach? {: id="network"}

By default, the scans reach whatever your cluster's pods can reach, so you can scan apps on your internal network as well as public ones. For each target:

-   **The address must work from inside the cluster.** Your cluster's DNS must resolve the target's hostname, and your network must route the cluster's traffic to it. Check from a test pod:

    ```bash
    kubectl run dast-check --namespace codacy --rm -it --restart=Never \
        --image=curlimages/curl -- curl -sI https://app.example.internal
    ```

-   **Firewalls in front of the target must accept traffic from the cluster's nodes.**

To limit the scans to public internet addresses, as on Codacy Cloud, set:

```yaml
active-analysis-manager:
  dast:
    internetAccessOnly: true
```

With this setting, the scan jobs carry the label `internet-access-only: "true"`, and a network policy keeps them away from private addresses. The chart's own object store works without changes. If you use your own object store on a private address, allow the scan jobs to reach it as described for [container scanning](container-scanning.md#requirements).

## Starting scans from your CI pipeline {: id="starting-scans-from-ci"}

You start scans from the **App scanning** tab, or with the Codacy API, for example after each deployment of your app. [Triggering DAST scans](../../codacy-api/examples/triggering-dast-scans.md) shows the API calls, with two changes on Codacy Self-hosted:

-   **Use your instance's address** instead of `https://app.codacy.com`, for example `https://codacy.example.com/api/v3/organizations/gh/my-organization/dast/targets`. See [using the Codacy API](../using-codacy/using-codacy-tools-with-codacy-self-hosted.md#api).
-   **Skip the IP address allowlist.** The scans run in your cluster, not from Codacy's addresses.

## What does your instance need? {: id="requirements"}

-   **Room for the scan jobs.** Each scan requests 0.5 vCPU and 2 GB of memory, and uses up to 1 vCPU. With 5 scans at once, that's up to 5 vCPUs and 10 GB on top of your analyses. See [requirements](../requirements.md).
-   **Access to Docker Hub during the scans.** Your cluster downloads `codacy/codacy-zap` from Docker Hub for the scans, with the Docker Hub credentials in the `docker-credentials` Secret that you created [when installing Codacy](../index.md#2-installing-codacy).
-   **A mirror that follows Docker Hub,** if your cluster pulls images through a registry mirror, a pull-through cache, or an internal registry. Copy `codacy/codacy-zap` at the tag your version uses, and point the scan jobs at your registry. The jobs use `<registry>/codacy/codacy-zap:<tag>`:

    ```yaml
    active-analysis-manager:
      config:
        activeAnalysisExecutor:
          dast:
            ecrUrl: registry.example.com
    ```

    <!-- TODO: verify: where to publish the ZAP image tag each release uses (0.5.3 in Dec 2026), like codacy.com/trivy-image for proactive SCA. -->

## See also

-   [App scanning](../../security/app-scanning.md), for how to add targets and read the results
-   [Container scanning](container-scanning.md), which runs in the same service
-   [Upgrading Codacy](../maintenance/upgrade.md)
