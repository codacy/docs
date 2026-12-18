---
description: Install and configure Codacy Self-hosted on Kubernetes, including a single machine with k3s.
---

# Installing Codacy Self-hosted

This documentation guides you on how to install Codacy Self-hosted on Kubernetes, including a single machine with k3s. Codacy supports Codacy Self-hosted v{{ self_hosted_oldest.version }} and later: see [supported versions](#supported-versions).

{% include-markdown "../assets/includes/self-hosted-next-version.md" %}

<!-- TODO: verify: this page describes the vNext preview, installed from the sh-vnext branch of codacy/chart. At release, add the version's row to data/self-hosted-versions.yml, replace the Git download in step 4 with the chart repository, and decide how the pages show the 17.x procedure while 17.x is supported. -->

!!! important
    **If you're running the legacy Codacy Self-hosted solution running on Docker** please contact <mailto:support@codacy.com> so that we can assist you with the migration to Codacy Self-hosted running on Kubernetes.

To install Codacy you must complete these main steps:

1.  **Setting up the system requirements**

    Ensure that your infrastructure meets the hardware and system requirements to run Codacy.

2.  **Installing Codacy**

    Install Codacy on the cluster using our [Helm chart](https://github.com/codacy/chart/) that includes all the necessary components and dependencies.

3.  **Configuring Codacy**

    Configure integrations with Git providers and set up monitoring.

The next sections include detailed instructions on how to complete each step of the installation process. Make sure that you complete each step before advancing to the next one.

## 1. Setting up the system requirements

Before you start, you must prepare and provision the database server and Kubernetes cluster that will host Codacy.

Review and set up the system requirements to run Codacy by following the instructions on the page below:

-   [System requirements](requirements.md)

Optionally, you can follow one of the guides below to create a new Kubernetes cluster that satisfies the characteristics described in the system requirements:

-   [Creating an Amazon EKS cluster](infrastructure/eks-quickstart.md)
-   [Creating a MicroK8s cluster](infrastructure/microk8s-quickstart.md), for Codacy Self-hosted 17.x and earlier
-   [Creating a k3s cluster](infrastructure/k3s-quickstart.md)

## 2. Installing Codacy

Install Codacy on an existing cluster using our Helm chart:

1.  Make sure that you have the following tools installed on your machine:

    -   [kubectl](https://kubernetes.io/docs/tasks/tools/install-kubectl/) within one minor version difference of your cluster

        !!! note
            **If you're using k3s** you don't need to install kubectl: the k3s installer adds it, as described in [creating a k3s cluster](infrastructure/k3s-quickstart.md).

    -   [Helm](https://helm.sh/docs/intro/install/) version 3.19 or later <!-- TODO: verify the oldest Helm version whose `helm dependency update` downloads from the repository URLs in the chart without `helm repo add`; 3.19.0 does -->

    -   [Git](https://git-scm.com/downloads), to download the chart

2.  Create a cluster namespace called `codacy` that will group all resources related to Codacy.

    ```bash
    kubectl create namespace codacy
    ```

3.  Add the Docker registry credentials provided by Codacy together with your license to a cluster Secret. This is necessary because some Codacy Docker images are currently private.

    Substitute `<docker_username>` and `<docker_password>` with the Docker registry username and password and run the following command:

    ```bash
    kubectl create secret docker-registry docker-credentials \
        --docker-username=<docker_username> \
        --docker-password=<docker_password> \
        --namespace codacy
    ```

4.  Download the Codacy chart, and the charts of the Codacy components it installs, into a new folder. The commands below use `~/codacy`; run the next steps from that folder too.

    !!! note
        Until this version of Codacy Self-hosted is released, Codacy's chart repository doesn't have it. You download it from the `sh-vnext` branch of the [chart's Git repository](https://github.com/codacy/chart/tree/sh-vnext) instead.

    ```bash
    mkdir -p ~/codacy && cd ~/codacy
    git clone --branch sh-vnext --depth 1 https://github.com/codacy/chart.git
    helm dependency update chart/codacy
    ```

    `helm dependency update` downloads about 20 charts into `chart/codacy/charts`. It needs outbound HTTPS to `charts.codacy.com`, `charts.rustfs.com`, and `raw.githubusercontent.com`.

5.  Copy the template file `values-production.yaml` out of the chart folder, so that downloading a newer chart doesn't overwrite your settings. Then use a text editor of your choice to edit the value placeholders as described in the comments.

    ```bash
    cp chart/codacy/values-production.yaml .
    chmod 600 values-production.yaml
    ```

    The file holds your passwords and secrets, so keep it readable only by you and out of version control.

    Note the following while editing the file:

    -   The services added in this version each use a database of their own, on the server and with the credentials of `global.defaultdb`. You don't need to add them to the file, but they must exist: see [preparing PostgreSQL for Codacy](requirements.md#preparing-postgresql-for-codacy).
    -   coverage-service's database, `coveragedb`, is on a second PostgreSQL server. Fill in its address and credentials under `global.coveragedb`.
    -   Set the license and the public key that Codacy gave you in `global.codacy.license` and `global.codacy.licensePublicKey`. Without a valid license, users can log in and see their existing results, but Codacy doesn't analyze any commits or pull requests.

        ```yaml
        global:
          codacy:
            license: <--- your Codacy license --->
            licensePublicKey: <--- the public key of your Codacy license --->
        ```

        Licenses of Codacy Self-hosted 17 and earlier don't work with this version: ask Codacy for a new one.

        <!-- TODO: verify: once Codacy's production signing key exists (SH-17), the chart may carry the public key as its default. Then drop licensePublicKey from this step. -->

6.  Create an address record on your DNS provider mapping the hostname you used in the previous step to the IP address of your Ingress controller.

    !!! important
        **If you're using k3s on a single machine** you must map the hostname to the public IP address of the machine running k3s.

7.  <span id="helm-upgrade">Install the Codacy chart using the file `values-production.yaml` created previously.</span>

    !!! important
        Replace the last line's `<your installation type>` with `small`, `medium`, `large`, or `evaluation`, to use the chart's sizing profile for your [installation type](requirements.md#standard-cluster-provisioning). The profile sets how many analyses and nightly scans run at once, and the replicas of the main components. Use the same profile, as the last `--values` file, every time you upgrade Codacy.

    ```bash
    helm upgrade --install codacy chart/codacy \
                 --namespace codacy \
                 --timeout 15m \
                 --values values-production.yaml \
                 --values chart/codacy/values-size-<your installation type>.yaml
    ```

    Before the services start, Helm runs a job that creates the databases of the new services that don't exist yet. If it fails, the command stops with an error: check the job's output with `kubectl logs -n codacy job/codacy-databases`.

8.  By now all the Codacy pods should be starting in the cluster. Run the following command **and wait for all the pods to have the status Running**, which can take several minutes:

    ```bash
    $ kubectl get pods -n codacy
    NAME                                                 READY   STATUS    RESTARTS   AGE
    codacy-ai-inventory-service-549c749859-76x9n         1/1     Running   0          9m12s
    codacy-analysis-scheduler-c574c768b-t5pm9            1/1     Running   2          9m12s
    codacy-api-85bf99fb44-bb9h5                          1/1     Running   0          9m12s
    codacy-api-85bf99fb44-k2x7w                          1/1     Running   0          9m12s
    codacy-engine-769d476ffc-tg4xz                       1/1     Running   0          9m12s
    codacy-engine-769d476ffc-w8n5q                       1/1     Running   0          9m12s
    codacy-fluent-bit-2fvts                              1/1     Running   0          9m12s
    codacy-metrics-aggregation-service-7d9c6b5f4-q4ldm   1/1     Running   0          9m12s
    codacy-portal-59544d7ffb-lprv9                       1/1     Running   0          9m12s
    codacy-rabbitmq-0                                    1/1     Running   0          9m12s
    codacy-ragnaros-57986954db-s9wmh                     1/1     Running   0          9m12s
    codacy-remote-provider-service-5755984dfb-x4msq      1/1     Running   0          9m12s
    codacy-rustfs-69568bd6d5-p2gfv                       1/1     Running   0          9m12s
    codacy-seat-service-75b74ffffb-jcstg                 1/1     Running   0          9m12s
    codacy-spa-7b998d5bbf-mntrk                          1/1     Running   0          9m12s
    codacy-srm-service-5644c5568c-dl5bg                  1/1     Running   1          9m12s
    codacy-support-bundle-dispatcher-7dcd74768-wp2dg     1/1     Running   0          9m12s
    codacy-tool-seccomp-profile-gthpd                    1/1     Running   0          9m12s
    codacy-tools-556b9cb958-z8mbh                        1/1     Running   0          9m12s
    codacy-tools-556b9cb958-c5r2j                        1/1     Running   0          9m12s
    codacy-unavailable-services-84d54f668f-hf2cw         1/1     Running   0          9m12s
    codacy-valkey-55859bc5bd-7v7r8                       1/1     Running   0          9m12s
    codacy-worker-manager-847c4ccf47-qjxzq               1/1     Running   0          9m12s
    ```

    Every node runs one `codacy-fluent-bit` pod, which collects the logs, and one `codacy-tool-seccomp-profile` pod, which installs the security profile of the analysis tools. There's no `codacy-listener` pod yet: Codacy starts one for each Git provider that you enable in the next section.

## 3. Configuring Codacy

After successfully installing Codacy on your cluster, you're now ready to perform the post-install configuration steps:

1.  Configure at least one of the following Git providers, so that you can log in to Codacy. Each page ends with a Helm upgrade that applies the new configuration: run the [command you used to install Codacy](#helm-upgrade) again.

    -   [GitHub Cloud](configuration/integrations/github-cloud.md)
    -   [GitHub Enterprise](configuration/integrations/github-enterprise.md)
    -   [GitLab Cloud](configuration/integrations/gitlab-cloud.md)
    -   [GitLab Enterprise](configuration/integrations/gitlab-enterprise.md)
    -   [Bitbucket Cloud](configuration/integrations/bitbucket-cloud.md)
    -   [Bitbucket Server](configuration/integrations/bitbucket-server.md)

    Check that the provider's listener pod is running, for example `codacy-listener-gh` for GitHub Cloud:

    ```bash
    kubectl get pods -n codacy | grep codacy-listener
    ```

2.  Use a browser to navigate to the Codacy hostname previously configured on the file `values-production.yaml`.

3.  Log in using your Git provider account. This automatically creates a Codacy administrator account with your credentials.

4.  Follow Codacy's onboarding process, which will guide you through the following steps:

    -   Creating an initial organization
    -   Adding repositories, which starts their first analysis
    -   Inviting users to Codacy

5.  Optionally, set up the integration with your [email](configuration/integrations/email.md) server so that Codacy can send notifications.

6.  As a last step we recommend that you [set up monitoring](configuration/monitoring.md) on your Codacy instance.

!!! note
    This version doesn't include the services behind coverage, the Jira and Slack integrations, DAST, and audit logs. Codacy hides the pages of the integrations, DAST, and audit logs. <!-- TODO: verify what the coverage pages show without coverage-service -->

If you run into any issues while configuring Codacy, be sure to [check our troubleshooting guide](troubleshoot/troubleshoot.md) for more help.

## Supported versions {: id="supported-versions"}

Every supported version of Codacy Self-hosted has the same features: see [what's available on Codacy Self-hosted](whats-available-on-codacy-self-hosted.md). The versions differ in the platforms they run on and in the tool versions they work with:

{{ self_hosted_table("analysis_cli", "coverage_reporter", "kubernetes", "microk8s", "postgresql") }}
