---
description: Configure which endpoints Codacy Self-hosted webhooks can reach, such as receivers on your private network or over http, and how to turn webhooks off.
---

# Webhooks

Codacy Self-hosted sends [webhooks](../../organizations/integrations/webhooks.md): a signed POST request to your endpoints each time Codacy finishes analyzing a branch or a pull request. Adding endpoints, the payload, verifying a delivery, and delivery behavior work as the Codacy Cloud page describes. This page covers what's different on Codacy Self-hosted, and the settings that change it.

{% include-markdown "../../assets/includes/self-hosted-next-version.md" %}

## What's different on Codacy Self-hosted {: id="differences"}

-   **Every organization has webhooks.** The chart installs the webhooks service by default, and each organization has the **Webhooks** page under **Integrations**, with no upgrade prompt.
-   **Endpoints on private networks work.** Codacy accepts an endpoint whose host resolves to a private address (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, or `fc00::/7`), because receivers for a Codacy Self-hosted instance are usually inside your network. Loopback and link-local addresses, such as `127.0.0.1` and `169.254.169.254`, stay refused.
-   **Endpoints use `https://`**, as on Codacy Cloud, unless you [allow `http://`](#changing-the-network-settings).
-   **Your Kubernetes cluster must reach the endpoint.** Codacy sends each delivery from a pod in the cluster, so a firewall or egress rule between the cluster and the endpoint drops the delivery.

## Changing the network settings {: id="changing-the-network-settings"}

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../index.md#helm-upgrade), and add the settings you want to change:

    ```yaml
    outbound-hooks-service:
      network:
        allowPrivateNetworks: true
        allowHttp: false
    ```

    -   **`allowPrivateNetworks`:** `true` by default. Set it to `false` to refuse private addresses as Codacy Cloud does, for example if all your receivers are on the public internet.
    -   **`allowHttp`:** `false` by default. Set it to `true` to also accept `http://` endpoints. The signature still proves that a delivery came from Codacy, but anyone on the network path can read the payload.

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade):

    ```bash
    helm upgrade --install codacy chart/codacy \
                 --namespace codacy \
                 --timeout 15m \
                 --values values-production.yaml \
                 --values chart/codacy/values-size-<your installation type>.yaml
    ```

1.  Restart the webhooks service, which reads its settings when it starts:

    <!-- TODO: verify and remove this step once a settings change restarts the pods on its own (SH-7) -->

    ```bash
    kubectl rollout restart deployment/codacy-outbound-hooks-service -n codacy
    ```

The settings apply to the endpoints you add from then on. Codacy also checks each endpoint's address again before every delivery, so turning `allowPrivateNetworks` off stops the deliveries to existing endpoints on private addresses. Turning `allowHttp` off doesn't affect existing `http://` endpoints: delete them if you no longer want deliveries over `http://`.

## Keeping the signing secrets readable {: id="signing-secrets"}

Codacy encrypts each endpoint's signing secret with a key derived from `global.play.cryptoSecret` in `values-production.yaml`, so you don't set a separate key for webhooks.

!!! warning
    Keep `global.play.cryptoSecret` the same across upgrades. If it changes, Codacy can't read the signing secrets of the existing endpoints and stops delivering to them. To recover, delete each endpoint and add it again, then give your receivers the new signing secrets.

## Turning webhooks off {: id="turning-webhooks-off"}

1.  Set `outbound-hooks-service.create` to `false` in `values-production.yaml`:

    ```yaml
    outbound-hooks-service:
      create: false
    ```

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade).

1.  Restart the Codacy website and the Codacy app, which read their settings when they start:

    <!-- TODO: verify and remove this step once a settings change restarts the pods on its own (SH-7) -->

    ```bash
    kubectl rollout restart deployment/codacy-api deployment/codacy-spa -n codacy
    ```

Codacy then hides the **Webhooks** page. The endpoints stay in the database, so turning the service back on restores them.

## See also

-   [Webhooks on Codacy Cloud](../../organizations/integrations/webhooks.md), for the payload, verifying a delivery, and delivery behavior
-   [Monitoring](monitoring.md)
