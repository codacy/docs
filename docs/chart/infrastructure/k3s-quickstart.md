---
description: Set up a single-node k3s cluster to run Codacy Self-hosted, including the NGINX Ingress Controller.
---

# Creating a k3s cluster

Follow the instructions below to set up a single-node k3s cluster from scratch, including the NGINX Ingress Controller that Codacy needs.

{% include-markdown "../../assets/includes/self-hosted-next-version.md" %}

[k3s](https://k3s.io/) is a lightweight, certified Kubernetes distribution packaged as a single binary. The project is [publicly available on GitHub](https://github.com/k3s-io/k3s).

<!-- TODO: verify: Codacy's development rig runs the vNext preview on k3s, installed with the same options as below, but behind a NodePort instead of ports 80 and 443. Confirm the k3s channel, the ingress-nginx chart version, and the outputs below on a fresh machine. -->

## 1. Prepare your environment {: id="prepare-your-environment"}

Prepare your environment to set up the k3s cluster.

-   You will need a machine running [Ubuntu Server 24.04 LTS](https://ubuntu.com/download/server) that:

    -   Is correctly provisioned with the resources described for a single node in the [system requirements](../requirements.md#kubernetes-or-microk8s-cluster-setup)
    -   Is able to establish a connection to the PostgreSQL instance described in the [system requirements](../requirements.md#postgresql-server-setup)
    -   Has nothing else listening on ports 80 and 443

-   Make sure that you have [Helm](https://helm.sh/docs/intro/install/) version 3.19 or later installed.

The next steps assume that you're starting from a clean install of Ubuntu Server and require that you run commands on a local or remote command line session on the machine.

## 2. Install k3s {: id="install-k3s"}

Install k3s on the machine:

1.  Make sure that the package `nfs-common` is installed. The pods of the analysis tools mount the files to analyze over NFS:

    ```bash
    sudo apt update && sudo apt install nfs-common -y
    ```

2.  Install k3s from the `v1.33` channel, without its bundled Traefik ingress controller. Codacy uses the NGINX Ingress Controller instead, which you install in the next section:

    ```bash
    curl -sfL https://get.k3s.io | INSTALL_K3S_CHANNEL=v1.33 INSTALL_K3S_EXEC="server --disable traefik" sh -
    ```

    The installer also adds the `kubectl` command, and starts k3s as a system service that starts again with the machine.

3.  Export your kubeconfig so that `kubectl` and Helm know on which cluster to install the charts:

    ```bash
    mkdir -p ~/.kube
    sudo cat /etc/rancher/k3s/k3s.yaml > ~/.kube/config
    chmod 600 ~/.kube/config
    ```

4.  Check that the node is ready:

    ```bash
    kubectl get nodes
    ```

    The output must show the machine with the status `Ready`, which can take a minute.

## 3. Install the NGINX Ingress Controller {: id="install-the-nginx-ingress-controller"}

Install the NGINX Ingress Controller, which receives the traffic to Codacy on ports 80 and 443:

1.  Download the configuration file [`values-nginx.yaml`](https://raw.githubusercontent.com/codacy/chart/sh-vnext/values-files/values-nginx.yaml) for the NGINX Ingress Controller:

    ```bash
    curl -sSLO https://raw.githubusercontent.com/codacy/chart/sh-vnext/values-files/values-nginx.yaml
    ```

2.  Install the NGINX Ingress Controller:

    ```bash
    helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
    helm repo update
    helm upgrade --install --namespace ingress-nginx --create-namespace --version 4.15.1 \
                 nginx-ingress ingress-nginx/ingress-nginx -f values-nginx.yaml
    ```

    <!-- 4.15.1 with the sh-vnext values-nginx.yaml installed and served Codacy on k3s v1.37.2+k3s1 (test install, 2026-12-11). Before chart commit 21a1a0b, values-nginx.yaml failed on 4.15.1 with a YAML parse error (controller.service.clusterIP "-"). -->
    <!-- TODO: verify: ingress-nginx 4.15.1 on the v1.33 channel (only tested on v1.37.2). The Kubernetes project retired ingress-nginx in March 2026, so there are no newer versions to pin. -->

3.  Check that the controller is running and that k3s exposes it on the machine's IP address:

    ```bash
    kubectl get service -n ingress-nginx
    ```

    The `nginx-ingress-ingress-nginx-controller` service must show type `LoadBalancer`, the machine's IP address under `EXTERNAL-IP`, and ports `80` and `443`. k3s's built-in load balancer binds those ports on the machine.

After these steps the k3s cluster is ready, with DNS, storage, and the NGINX Ingress Controller working.

## Notes on installing Codacy {: id="notes-on-installing-codacy"}

You can now follow the generic [Codacy installation instructions](../index.md#2-installing-codacy) but please note the following:

-   You don't need an extra values file for k3s. k3s keeps the kubelet's files in the default folder and allows privileged pods.
-   Add the sizing profile for your team as the last line of the `helm upgrade` command, for example `--values chart/codacy/values-size-small.yaml` for 25 to 50 developers on a machine with 16 vCPUs and 48 GB. To evaluate Codacy on a machine with 12 to 16 GB, use `values-size-evaluation.yaml` instead. The profiles are in the chart's folder, and the [system requirements](../requirements.md#standard-cluster-provisioning) describe each one.
