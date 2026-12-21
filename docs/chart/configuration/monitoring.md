---
description: Monitor Codacy Self-hosted with Prometheus and Grafana, and read the dashboards that show the analysis queue, running analyses, failures, and cluster capacity.
---

<!-- TODO: verify: this page describes the vNext preview, installed from the sh-vnext branch of codacy/chart, like ../index.md. -->

# Monitoring

Codacy Self-hosted reports its metrics to [Prometheus](https://prometheus.io) and ships [Grafana](https://grafana.com) dashboards built on them. The dashboards show which repositories are waiting for analysis, the analyses running, the ones that failed, and whether your cluster has room for more.

{% include-markdown "../../assets/includes/self-hosted-next-version.md" %}

You can use the Prometheus and Grafana you already run, or install them alongside Codacy. Either way, one values file switches on Codacy's side.

## What does Codacy provide?

Monitoring is off by default. When you switch it on, the Codacy chart adds:

-   **Metrics:** Codacy's services serve their metrics for Prometheus, and so does RabbitMQ, the message broker that Codacy's services use to hand work to each other.
-   **ServiceMonitors:** a resource of the [Prometheus Operator](https://prometheus-operator.dev/) that tells Prometheus where to collect each service's metrics, so you don't write any scrape configuration.
-   **Grafana dashboards:** stored as ConfigMaps with the label `grafana_dashboard: "1"`, which Grafana's dashboard sidecar loads without an import step:
    -   **Codacy / Analysis:** the analysis queue, running analyses, failures, cluster capacity, and the health of Codacy's services. See [reading the Codacy / Analysis dashboard](#reading-the-codacy-analysis-dashboard).
    -   **RabbitMQ:** the broker's queued messages, message rates, connections, and the resources left before it stops accepting messages.
    -   **Tools / Overview:** the memory, CPU, requests, and queue of the service that manages Codacy's analysis tools.

To set it up:

1.  Make Prometheus and Grafana ready for Codacy: [use the ones you already run](#using-your-own-prometheus-and-grafana), or [install them](#setting-up-monitoring-using-grafana-prometheus-and-loki).
1.  [Switch on Codacy's metrics and dashboards](#5-enable-service-dashboards).
1.  [Open Grafana](#opening-grafana) and [read the dashboard](#reading-the-codacy-analysis-dashboard).

## Using your own Prometheus and Grafana

Codacy works with any Prometheus and Grafana that meet the requirements below. The examples show the values to set if you installed them with the [kube-prometheus-stack](https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack) chart.

1.  **The ServiceMonitor resource exists in your cluster.** Check that it does:

    ```bash
    kubectl get crd servicemonitors.monitoring.coreos.com
    ```

    Without it, the Helm upgrade that switches on Codacy's monitoring fails, because Kubernetes doesn't know the resource. The kube-prometheus-stack chart installs it.

1.  **Prometheus selects Codacy's ServiceMonitors.** Codacy's ServiceMonitors are in Codacy's namespace and carry no label for a specific Prometheus. By default, kube-prometheus-stack's Prometheus only selects ServiceMonitors labeled with its own Helm release, so it ignores Codacy's. To make it select every ServiceMonitor in every namespace, set:

    ```yaml
    prometheus:
      prometheusSpec:
        serviceMonitorSelectorNilUsesHelmValues: false
    ```

1.  **Grafana loads dashboards from Codacy's namespace.** By default, Grafana's dashboard sidecar only looks for dashboards in Grafana's own namespace. Make it search every namespace, or set `searchNamespace` to the namespace where Codacy is installed:

    ```yaml
    grafana:
      sidecar:
        dashboards:
          enabled: true
          label: grafana_dashboard
          labelValue: "1"
          searchNamespace: ALL
    ```

    If your sidecar watches a label with a different name, set that name in `global.metrics.grafana.label` in Codacy's values. The label's value is always `"1"`.

If your Grafana has no dashboard sidecar, for example because it runs outside the cluster, import the dashboards instead. They're in the folder `chart/codacy/dashboards` of the chart you downloaded to install Codacy. Follow [Grafana's instructions to import a dashboard](https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/import-dashboards/), and note that:

-   `codacy-analysis.json` has a data source selector at the top, so it works with any Prometheus data source.
-   `rabbitmq-dashboard.json` reads from the Prometheus data source named `Prometheus`.

## Installing Prometheus and Grafana {: id="setting-up-monitoring-using-grafana-prometheus-and-loki"}

If you don't run Prometheus and Grafana yet, install them with the [kube-prometheus-stack](https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack) chart and the values file that Codacy provides. The values file already meets the [requirements for using your own Prometheus and Grafana](#using-your-own-prometheus-and-grafana).

<!-- TODO: verify: kube-prometheus-stack 39.9.0 (Grafana 9.0.5) and the Prometheus Operator 0.58.0 resources are the versions this page has always used, and the ones the vNext preview was tested with on the DigitalOcean development cluster. Decide whether to move to current versions before the release, and test the install again if so. -->

1.  <span id="1-install-custom-resources">Add the custom resources that the monitoring bundle needs to your cluster:</span>

    ```bash
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_alertmanagerconfigs.yaml
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_alertmanagers.yaml
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_podmonitors.yaml
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_probes.yaml
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_prometheuses.yaml
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_prometheusrules.yaml
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_servicemonitors.yaml
    kubectl apply --server-side -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/v0.58.0/example/prometheus-operator-crd/monitoring.coreos.com_thanosrulers.yaml
    ```

1.  <span id="4-installing-prometheus-and-grafana">Copy the values file for the bundle out of the chart you downloaded to install Codacy, so that downloading a newer chart doesn't overwrite your settings:</span>

    ```bash
    cp chart/values-files/values-prometheus-operator.yaml .
    chmod 600 values-prometheus-operator.yaml
    ```

1.  Edit the following values in `values-prometheus-operator.yaml`:

    -   **`grafana.adminPassword`:** the password of Grafana's `admin` user.
    -   **`grafana.ingress.hosts`:** the hostname for Grafana, if you'll open it through your Ingress controller. To open it only with `kubectl port-forward` instead, set `grafana.ingress.enabled` to `false`. See [opening Grafana](#opening-grafana).

    The file holds Grafana's password, so keep it readable only by you and out of version control.

1.  Install the bundle in the namespace `monitoring`. Keep the release name `monitoring`: the values file uses it to point Grafana at Prometheus.

    ```bash
    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
    helm repo update

    helm upgrade --install --atomic --timeout 600s monitoring prometheus-community/kube-prometheus-stack \
      --version 39.9.0 --namespace monitoring --create-namespace --values values-prometheus-operator.yaml
    ```

## Switching on Codacy's metrics and dashboards {: id="5-enable-service-dashboards"}

1.  Create a file named `values-monitoring.yaml` with the following content:

    ```yaml
    global:
      metrics:
        kamon:
          enabled: true
          prometheusReporter:
            enabled: true
        serviceMonitor:
          enabled: true
        grafana:
          enabled: true
    ```

    `kamon` makes Codacy's services serve their metrics, `serviceMonitor` adds the ServiceMonitors for Prometheus, and `grafana` adds the dashboards.

1.  Apply it with a Helm upgrade: run the command [used to install Codacy](../index.md#helm-upgrade) with `--values values-monitoring.yaml` added, and your sizing profile still last.

    ```bash
    helm upgrade --install codacy chart/codacy \
                 --namespace codacy \
                 --timeout 15m \
                 --values values-production.yaml \
                 --values values-monitoring.yaml \
                 --values chart/codacy/values-size-<your installation type>.yaml
    ```

    Codacy's services restart once to start serving their metrics. RabbitMQ doesn't restart.

1.  Keep `values-monitoring.yaml` next to `values-production.yaml`, and add it to every future Helm upgrade of Codacy. Without it, an upgrade switches monitoring off again.

Prometheus starts collecting Codacy's metrics within a few minutes, and the dashboards appear in Grafana's list of dashboards.

## Opening Grafana

How you open Grafana depends on how you set up its access:

-   **Through your Ingress controller:** create an address record on your DNS provider mapping Grafana's hostname to the IP address of your Ingress controller. Then open `https://<grafana hostname>`. Grafana's login page is then reachable by anyone who can reach your Ingress controller, so use TLS: uncomment the `tls` section of `values-prometheus-operator.yaml` and create the secret as its comments describe.
-   **From your computer, with `kubectl`:** forward a local port to Grafana's service, and keep the command running while you use Grafana:

    ```bash
    kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80
    ```

    Then open `http://localhost:3000`. The service name `monitoring-grafana` comes from the release name `monitoring`. If you use your own Grafana, forward to its service instead.

If you installed Grafana with Codacy's values file, log in as `admin` with the password you set in `grafana.adminPassword`.

## Reading the Codacy / Analysis dashboard

Open **Codacy / Analysis** in Grafana and select the namespace where Codacy is installed in **Namespace**, at the top of the dashboard. Each panel also describes itself: hover the information icon next to its title.

The dashboard has five sections.

### Analysis queue

This section shows what's waiting for analysis and what's running now.

-   **Repositories waiting:** repositories that Codacy queued for an update, after new commits, branches, or pull requests, and hasn't picked up yet. It's normally zero, or a short burst after pushes. A number that keeps growing means Codacy can't keep up: check that the listener pods are running and read their logs.
-   **Repositories being updated:** repositories that Codacy is fetching commits for and creating analyses for, right now.
-   **Analyses running:** one per commit or pull request being analyzed. It can't exceed worker-manager's limits in `global.workerManager.workers.config`, such as `dedicatedMax`.
-   **Tool pods running:** the analysis tools running now. Each analysis runs up to four tools at a time.
-   **Repositories in the queue, by provider:** the queue over time, one line per Git provider. Waiting repositories should fall back to zero after each burst.
-   **Analyses and tool pods running:** analyses and tool pods over time. Analyses flat at their maximum while repositories keep waiting means analysis capacity is the limit: raise the limits in `global.workerManager.workers.config`, and add nodes if the cluster has no room for more.

### Failures

-   **Failed analyses (per hour):** analyses that failed in each hour. Occasional failures happen. If they're steady, open the commit's analysis logs in Codacy.
-   **Tool pods killed for memory (per hour):** tool pods that Kubernetes stopped because they used more memory than their limit. The issues of those tools are missing from that analysis. If this happens often, give the tools more memory, or check how much memory your nodes have free.
-   **Queue retries, by provider:** repository updates that Codacy had to retry after an error or timeout from the Git provider. Retries that keep growing usually mean a problem with the Git provider or with Codacy's access to it.

### Capacity

-   **Pods waiting for room on a node:** Codacy pods that can't start yet, usually tool pods waiting for free CPU or memory. Short waits while an analysis starts are normal. Pods waiting for minutes mean the cluster is too small for the analysis load.
-   **Nodes: CPU and memory used:** CPU and memory used across your cluster's nodes. When either stays close to the nodes' capacity, analyses slow down.
-   **Memory requested by Codacy:** the memory that Codacy's pods reserve, as a share of what your nodes can allocate. It rises while analyses run, because each tool pod reserves its memory.

### Services

-   **Services answering metrics:** whether Prometheus can read each service's metrics. A service shown as down is stopped or restarting. <!-- TODO: verify: codacy-ragnaros always shows as down, because ragnaros doesn't serve metrics although the chart adds its ServiceMonitor. Fix the chart or ragnaros before the release, or say so here. -->
-   **Restarts in the last hour:** containers that restarted. A service that restarts again and again, for example after running out of memory, needs its logs read.
-   **Database connection timeouts:** how often a service waited too long for a database connection, per 15 minutes. A steady number points at the database: too few connections allowed, or a slow server.

### Message backlog (RabbitMQ)

-   **Messages waiting, by queue:** messages waiting in each RabbitMQ queue for the service that reads it. Short peaks are normal. A queue that keeps growing means the service that reads it is down, restarting, or too slow, and the queue's name says which service that is.
-   **Messages in queues nobody reads:** messages in queues that no service reads. Either the service that reads the queue is down, or a component that no longer runs left the queue behind. Such a queue only grows: check the service, or delete the queue if nothing should read it.

## Collecting logs with Loki

Codacy's dashboards don't need logs. To also collect the logs of Codacy's pods in Grafana, install [Loki](https://grafana.com/oss/loki/), a log aggregation system, and Promtail, an agent that ships the logs of each node to Loki. Codacy's values file for the Prometheus bundle already adds Loki as a data source in Grafana.

<!-- TODO: verify: Loki chart 2.16.0 and Promtail chart 2.2.0 are the versions this page has always used; they weren't tested with the vNext preview. Grafana has replaced Promtail with Grafana Alloy, so decide whether to keep this section, update it, or point to Grafana's own instructions. -->

### Installing Loki {: id="2-installing-loki"}

Copy the configuration file for Loki out of the chart you downloaded to install Codacy, and install it by running the commands below. While the default storage class setting for Loki persistence should suit most use cases, you may need to adjust it to your specific Kubernetes installation. On k3s, its default storage class `local-path` works as it is.

```bash
cp chart/values-files/values-loki.yaml .

helm repo add grafana https://grafana.github.io/helm-charts

helm upgrade --install --atomic --timeout 600s loki grafana/loki \
  --version 2.16.0 --namespace monitoring --create-namespace --values values-loki.yaml
```

### Installing Promtail {: id="3-installing-promtail"}

Copy the configuration file for Promtail out of the chart you downloaded to install Codacy, and install it by running the commands below.

```bash
cp chart/values-files/values-promtail.yaml .

helm upgrade --install --atomic --timeout 600s promtail grafana/promtail \
  --version 2.2.0 --namespace monitoring --values values-promtail.yaml
```

## Crow {: id="setting-up-monitoring-using-crow"}

Codacy Self-hosted no longer installs Crow, the earlier built-in monitoring page at `/monitoring`. The [Codacy / Analysis dashboard](#reading-the-codacy-analysis-dashboard) shows the same information: the repositories waiting for analysis and the analyses running.

When you upgrade from an earlier version, the upgrade removes Crow and deletes its RabbitMQ queue. Crow's database, `crow`, stays on your PostgreSQL server: delete it once you no longer need its data.

To keep Crow running while you move to the dashboards:

1.  Keep the `crow` database.

1.  Add the following to your `values-production.yaml`. If you already set `codacy-ingress.ingress.extraPaths`, add the entry to your list instead:

    ```yaml
    crow:
      create: true
    codacy-ingress:
      ingress:
        extraPaths:
          - path: /monitoring
            pathType: ImplementationSpecific
            backend: { service: { name: codacy-crow, port: { name: http } } }
    ```

1.  Set your own password for Crow in `global.crow.config.passwordAuth.password`. Crow's default user is `codacy` with the password `C0dacy123`, so anyone who can reach Codacy could otherwise log in.

1.  Apply it with a Helm upgrade, running the command [used to install Codacy](../index.md#helm-upgrade).
