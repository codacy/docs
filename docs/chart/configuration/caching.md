---
description: Configure Codacy Self-hosted to use an external NFS server to improve the performance of the cloned repository cache.
---

# Caching

Codacy Self-hosted includes a built-in NFS server provisioner that deploys a shared volume to cache the cloned repository files while they're being analyzed by each tool. However, if you're dealing with big repositories or a high volume of analysis, using an NFS server external to the cluster will improve the performance of the cache.

To use your own external NFS server:

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../index.md#helm-upgrade).

1.  Set `listener.nfsserverprovisioner.enabled: "false"` and define the remaining `listener.cache.*` values as described below:

    ```yaml
    listener:
      nfsserverprovisioner:
        enabled: false
      cache:
        name: listener-cache
        path: /data
        nfs:
          server: <NFS_SERVER_IP> # IP address of the external NFS server
          path: /var/nfs/data/ # External NFS server directory or file system to be mounted
    ```

1.  Apply the new configuration by performing a Helm upgrade. To do so execute the command [used to install Codacy](../index.md#helm-upgrade):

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

1.  Validate that the `repository-listener` pod  is now using the external NFS server:

    ```bash
    $ kubectl describe pod -n codacy codacy-listener-<...>

    [...]

    Volumes:
    listener-cache:
        Type:      NFS (an NFS mount that lasts the lifetime of a pod)
        Server:    <NFS_SERVER_IP>
        Path:      /var/nfs/data/
        ReadOnly:  false
    ```
