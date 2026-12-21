---
description: The Codacy features and tools available on Codacy Self-hosted v10.0 and later, where they differ from Codacy Cloud, and what's only on Codacy Cloud.
---

# What's available on Codacy Self-hosted

Codacy Self-hosted has the same features in every supported version, from v{{ self_hosted_oldest.version }} to v{{ self_hosted_latest.version }}. Later versions add support for newer Kubernetes and PostgreSQL versions and update the bundled tools. To check the versions each release supports, see [Supported versions](index.md#supported-versions).

The rest of the documentation describes Codacy Cloud. Use this page to find out which of those pages apply to your Codacy Self-hosted instance.

The next version of Codacy Self-hosted, planned for January 2027, adds features. See [Next version of Codacy Self-hosted](#next-version).

## Available on Codacy Self-hosted {: id="available"}

These pages apply to Codacy Self-hosted. Where a page needs your instance URL or a tool version, [Using Codacy tools with Codacy Self-hosted](using-codacy/using-codacy-tools-with-codacy-self-hosted.md) lists the changes:

-   **Repositories:** the [repository dashboard](../repositories/repository-dashboard.md), [Commits](../repositories/commits.md), [Files](../repositories/files.md), [Issues](../repositories/issues.md), [Coverage](../repositories/coverage.md), and [Pull requests](../repositories/pull-requests.md)
-   **Repository configuration:** [code patterns](../repositories-configure/configuring-code-patterns.md), [submodules](../repositories-configure/using-submodules.md) (with [these changes](using-codacy/using-codacy-tools-with-codacy-self-hosted.md#submodules)), and the [Codacy configuration file](../repositories-configure/codacy-configuration-file.md)
-   **Coverage:** [Codacy Coverage Reporter](../coverage-reporter/index.md) (with [these changes](using-codacy/using-codacy-tools-with-codacy-self-hosted.md#coverage-reporter))
-   **Local analysis:** [client-side tools](../repositories-configure/local-analysis/client-side-tools.md), with the Codacy Analysis CLI version for your Codacy Self-hosted version (see [these changes](using-codacy/using-codacy-tools-with-codacy-self-hosted.md#client-side-tools))
-   **Organizations:** the [organization overview](../organizations/reporting/organization-overview.md), [managing repositories](../organizations/managing-repositories.md), [managing people](../organizations/managing-people.md), [coding standards](../organizations/using-coding-standards.md), and [roles and permissions](../organizations/roles-and-permissions-for-organizations.md)
-   **Codacy API:** [using the Codacy API](../codacy-api/using-the-codacy-api.md) (with [these changes](using-codacy/using-codacy-tools-with-codacy-self-hosted.md#api)) and [API tokens](../codacy-api/api-tokens.md)

## Different on Codacy Self-hosted {: id="different"}

Some features work differently on Codacy Self-hosted:

-   **Branches:** [Managing branches](using-codacy/managing-branches.md) has its own page, including the option to enable new branches automatically.
-   **Quality settings:** quality gates and quality goals are on one page, [Adjusting quality settings](using-codacy/adjusting-quality-settings.md), instead of the separate pages for [quality gates](../repositories-configure/adjusting-quality-gates.md) and [quality goals](../repositories-configure/adjusting-quality-goals.md).
-   **File extensions:** instead of [Languages](../repositories-configure/languages.md), see [Configuring file extensions](using-codacy/configuring-file-extensions.md).
-   **Ignored files:** you ignore files and folders from the repository Settings, not with ignore rules. See [Ignoring files](using-codacy/ignoring-files.md) instead of the [Codacy Cloud page](../repositories-configure/ignoring-files.md).
-   **Integrations:** [Jira](using-codacy/jira-integration.md), [Slack](using-codacy/slack-integration.md), and [webhooks](using-codacy/webhook-notifications.md) are set up for each repository, not for the organization.
-   **File size limit:** you can [change the 150 KB limit](configuration/file-size-limit.md).
-   **Security:** each repository has a [Security Monitor](using-codacy/security-monitor.md). Codacy Self-hosted doesn't include [Security and risk management](../security/index.md).

## Only on Codacy Cloud {: id="cloud-only"}

These features aren't available on Codacy Self-hosted:

-   **Security:** [Security and risk management](../security/index.md), including [findings](../security/findings.md), [reports](../security/reports.md), [dependencies](../security/dependencies.md), [app scanning](../security/app-scanning.md), and [container scanning](../security/container-scanning.md)
-   **Codacy AI:** [Codacy AI](../codacy-ai/codacy-ai.md) and the [AI risk hub](../organizations/ai-risk-hub.md)
-   **Developer tools:** [Codacy Guardrails](../codacy-guardrails/codacy-guardrails-getting-started.md), the [Visual Studio Code](../getting-started/integrating-codacy-with-visual-studio-code.md) and [IntelliJ](../getting-started/integrating-codacy-with-intellij-ides.md) extensions, the [Codacy Cloud CLI](../codacy-cloud-cli/index.md), and [Codacy Skills](../codacy-skills/index.md)
-   **Organizations:** [gate policies](../organizations/using-gate-policies.md), [segments](../organizations/segments.md), [audit logs](../organizations/audit-logs-for-organizations.md), [Issues metrics](../organizations/reporting/issues-metrics.md), [Codacy usage](../organizations/reporting/codacy-usage.md), organization-level [Jira](../organizations/integrations/jira-integration.md), [Slack](../organizations/integrations/slack-integration.md), and [webhooks](../organizations/integrations/webhooks.md), and [default Git provider settings](../organizations/integrations/default-git-provider-integration-settings.md)
-   **Your account:** [user session management](../account/user-session-management.md)
-   **Enterprise Cloud:** [GitHub Enterprise Cloud](../enterprise-cloud/github-enterprise-cloud.md)
-   **Tools:** Trivy, Opengrep, Lizard, Ruff, Biome, SQLFluff, and jscpd. The [supported languages and tools](../getting-started/supported-languages-and-tools.md) page lists every tool on Codacy Cloud. To check the tools and tool versions your Codacy Self-hosted version ships, see its [release note](../release-notes/self-hosted/index.md).

## Next version of Codacy Self-hosted {: id="next-version"}

<!-- TODO: verify: at release, add the version's row to data/self-hosted-versions.yml, move these lines into the sections above for that version, and update the Trivy and container scanning entries under "Only on Codacy Cloud". -->

The next version of Codacy Self-hosted, planned for January 2027, adds these features. If you run Codacy Self-hosted v{{ self_hosted_latest.version }} or earlier, the sections above still apply to you.

-   **Webhooks:** every organization can send [webhooks](configuration/webhooks.md) when Codacy finishes analyzing a branch or a pull request.
-   **Proactive SCA:** in organizations that have SCA, Codacy re-scans the dependencies of your repositories every night with Trivy. See [Proactive SCA](configuration/proactive-sca.md).
-   **Container scanning:** Codacy scans the SBOMs of your Docker images every night. It's off by default. See [Container scanning](configuration/container-scanning.md).
-   **Monitoring:** Prometheus metrics and Grafana dashboards for the analysis queue, running analyses, failures, and cluster capacity. See [Monitoring](configuration/monitoring.md).
-   **A single machine:** you can install Codacy on one machine with [k3s](infrastructure/k3s-quickstart.md), and size the cluster for your team with [sizing profiles](requirements.md#standard-cluster-provisioning).

## See also

-   [Installing Codacy Self-hosted](index.md)
-   [Upgrading Codacy](maintenance/upgrade.md)
