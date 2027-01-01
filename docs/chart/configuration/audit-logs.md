---
description: How audit logs work on Codacy Self-hosted, the license that turns them on, how long Codacy keeps the events and where, and how to turn audit logs off.
---

# Audit logs

Codacy logs important events in your organizations, such as who changed a gate policy, invited people, or ignored a security item. Viewing the events, exporting them, and the list of events that Codacy logs work as [Audit logs for organizations](../../organizations/audit-logs-for-organizations.md) describes. This page covers what's different on Codacy Self-hosted, and the settings that change it.

{% include-markdown "../../assets/includes/self-hosted-next-version.md" %}

## What's different on Codacy Self-hosted {: id="differences"}

-   **Your license turns audit logs on.** If your Codacy Self-hosted license includes audit logs, Codacy logs the events of every organization on your instance, and organization admins see them on the **Audit logs** page of their organization settings. Without audit logs in your license, the page shows how to get them, and Codacy doesn't log any events. To add audit logs to your license, contact your Codacy representative and then [update your license](../maintenance/license.md).
-   **The history starts when your license includes audit logs.** Codacy doesn't log events from before that, or while your license doesn't include audit logs. After you [update your license](../maintenance/license.md), organizations get audit logs within an hour.
-   **Your Codacy administrators appear under their own email.** On Codacy Cloud, the actions of Codacy staff appear as Codacy support. On Codacy Self-hosted, the users with access to the **Admin** area are your own staff, so their actions show their email like everyone else's.
-   **The Codacy API uses your instance's address.** To export the events, call the endpoint on your own Codacy instance, for example `https://codacy.example.com/api/v3/organizations/gh/my-organization/audit?from=<FROM>&to=<TO>`. See [using the Codacy API](../using-codacy/using-codacy-tools-with-codacy-self-hosted.md#api).
-   **Without a valid license, Codacy stops logging events.** While your license is missing, invalid, or past its grace days, the **Audit logs** page shows how to get audit logs. The events already logged stay, and appear again once you add a valid license that includes audit logs. See [what happens without a valid license](../maintenance/license.md#without-a-valid-license).

## Where Codacy keeps the events {: id="storage"}

Codacy keeps the events in the `audit` database, on the PostgreSQL server of `global.defaultdb` in your `values-production.yaml`:

-   **If you use your own PostgreSQL server,** Codacy creates the database when you install or upgrade, as long as the `codacy` user can create databases. Otherwise, create it yourself as [the requirements](../requirements.md#postgresql-server-setup) describe. To put it on another server, set `host`, `service.port`, `postgresqlUsername`, `postgresqlPassword`, or `postgresqlDatabase` under `global.auditdb`.
-   **Include the `audit` database in your backups,** with Codacy's other databases.
-   **When someone deletes an organization,** Codacy erases its events the next night, together with the rest of the organization's data.

## Changing how long Codacy keeps the events {: id="retention"}

Codacy keeps each event for 365 days by default, as on Codacy Cloud, and deletes older events every hour.

1.  Edit the file `values-production.yaml` that you [used to install Codacy](../index.md#helm-upgrade), and set the number of days:

    ```yaml
    audit-service:
      retentionDays: 365
    ```

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade).

The new period applies to every event, including those already logged: lowering it deletes the older events within the hour, and raising it keeps the events that aren't deleted yet for longer. Events that Codacy already deleted don't come back.

The **Audit logs** page lets you pick dates up to one year back. If you keep the events for longer, use the [Codacy API](../../organizations/audit-logs-for-organizations.md#exporting-audit-logs) to read the older ones.

## Turning audit logs off {: id="turning-audit-logs-off"}

1.  Set `audit-service.create` to `false` in `values-production.yaml`:

    ```yaml
    audit-service:
      create: false
    ```

1.  Apply the new configuration with a Helm upgrade, using the command [used to install Codacy](../index.md#helm-upgrade).

Codacy then hides the **Audit logs** page and stops logging events, even if your license includes audit logs. The events already logged stay in the `audit` database, so turning the service back on shows them again, except those older than the retention period.

## See also

-   [Audit logs for organizations](../../organizations/audit-logs-for-organizations.md), for the **Audit logs** page, exporting the events, and the list of events that Codacy logs
-   [Updating your Codacy license](../maintenance/license.md)
