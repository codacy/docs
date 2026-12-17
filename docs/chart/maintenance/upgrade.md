---
description: Instructions on how to upgrade Codacy Self-hosted to the latest stable version.
---

# Upgrading Codacy

To upgrade Codacy Self-hosted to the latest stable version:

1.  [Check the release notes](https://docs.codacy.com/release-notes/#self-hosted) for all Codacy Self-hosted versions between your current version and the most recent version for breaking changes and follow the instructions they provide.

    !!! warning
        Failing to follow the steps to deal with breaking changes can cause the upgrade to fail or cause problems while Codacy is running.

        **In particular, [Codacy Self-hosted v5.0.0](https://docs.codacy.com/release-notes/self-hosted/self-hosted-v5.0.0/) drops the support for legacy manual organizations**.

    {%
        include-markdown "../assets/includes/self-hosted-version.txt"
    %}

1.  Store all your currently defined configuration values in a file:

    ```bash
    helm get values codacy \
                    --namespace codacy \
                    --output yaml > codacy.yaml

    ```

    !!! note
        If you installed Codacy on a Kubernetes namespace different from `codacy`, make sure that you adjust the namespace when executing the commands in this page.

1.  Review the values stored in the file `codacy.yaml`, making any changes if necessary.

1.  Perform the upgrade using the values stored in the file:

    ```bash
    helm repo update
    helm upgrade codacy codacy-stable/codacy \
                 --version {{ self_hosted_latest.version }} \
                 --namespace codacy \
                 --values codacy.yaml
    ```

    !!! note "Changed settings restart only what uses them"
        After the upgrade, Codacy restarts the components whose settings changed, and only those, so new values apply without restarting anything by hand. `kubectl logs job/codacy-settings-restart --namespace codacy` shows which components it restarted. To skip these restarts, set `upgrade.restartOnSettingsChange` to `false`.

    !!! note "Upgrading from v17: a new RabbitMQ"
        The upgrade replaces the bundled RabbitMQ 3.8 with RabbitMQ 4.2, which can't read the old broker's data, so the new broker starts empty on a volume of its own:

        -   Before the upgrade changes anything, it waits up to 5 minutes for Codacy's services to finish the messages already waiting in the old broker. Any it couldn't wait for are listed in the output of `kubectl logs job/codacy-rabbitmq-drain --namespace codacy`. Set `upgrade.rabbitmqDrainMinutes` to change the wait.
        -   The old broker's volume, `data-codacy-rabbitmq-ha-0`, stays. Delete it once Codacy works on the new version.
        -   If your values set `rabbitmq-ha.replicaCount` above 1 or set `rabbitmq-ha.image`, the upgrade stops with a message that names the value: remove it and run the upgrade again.

    !!! note "Upgrading from v17: 64-bit ids"
        Before the upgrade changes anything, it widens 12 id columns in the `analysis` database from 32-bit to 64-bit, so their ids can't run out. Later upgrades find nothing left to do.

        -   PostgreSQL rewrites each table while it widens it, and Codacy can't read or write that table until it's done. On large databases, plan for a longer maintenance window, and add `--timeout 30m` to the `helm upgrade` command: the default of 5 minutes may not be enough. In our tests, 30 million rows took under a minute. <!-- TODO: verify: timing on a managed PostgreSQL (SH-43); the 33 s figure is from a laptop with a local SSD. -->
        -   Rewriting a table needs free disk space on the database server about the size of the table and its indexes.
        -   `kubectl logs job/codacy-bigint-ids --namespace codacy` lists each column and how long it took. If a table stays in use for too long, the upgrade stops: run it again, and the job carries on from where it stopped. To upgrade without widening the columns, set `upgrade.bigintIds` to `false`.
        -   If you restore Codacy's databases from a dump after the upgrade, run the same `helm upgrade` command again once the restore is done: the restored tables come back with 32-bit ids.

1.  Update your Codacy command-line tools to the versions that Codacy Self-hosted v{{ self_hosted_latest.version }} works with:

    <!-- The lowercase "codacy" and "github" below are inside URLs that Vale reads as prose because of the template variable. -->
    <!-- vale Vale.Terms = NO -->
    -   [Codacy Analysis CLI {{ self_hosted_latest.analysis_cli }}](https://github.com/codacy/codacy-analysis-cli/releases/tag/{{ self_hosted_latest.analysis_cli }})
    -   [Codacy Coverage Reporter {{ self_hosted_latest.coverage_reporter }}](https://github.com/codacy/codacy-coverage-reporter/releases/tag/{{ self_hosted_latest.coverage_reporter }})
    <!-- vale Vale.Terms = YES -->
