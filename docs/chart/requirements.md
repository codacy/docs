---
description: Before installing Codacy Self-hosted you must ensure that you have your infrastructure correctly provisioned and configured.
---

# System requirements

Before installing Codacy Self-hosted you must ensure that you have the following infrastructure correctly provisioned and configured:

-   [Git provider](#git-provider)
-   [Kubernetes cluster](#kubernetes-or-microk8s-cluster-setup)
-   [PostgreSQL server](#postgresql-server-setup)

The next sections describe in detail how to set up these prerequisites.

{% include-markdown "../assets/includes/self-hosted-next-version.md" %}

## Git provider

To use Codacy Self-hosted, you must use one or more of our [supported Git providers](../faq/general/which-platforms-and-technologies-does-codacy-support.md#supported-version-control-systems-and-git-providers). In particular, if you're using a self-hosted Git provider, make sure that your version is supported by Codacy.

## Kubernetes cluster setup {: id="kubernetes-or-microk8s-cluster-setup"}

The cluster running Codacy must satisfy the following requirements:

-   The infrastructure hosting the cluster must be provisioned with the hardware and networking requirements described below
-   The orchestration platform managing the cluster must be [Kubernetes](https://kubernetes.io/), at a version that your Codacy Self-hosted version supports. To run Codacy on one machine, use [k3s](https://k3s.io/), as described in [creating a k3s cluster](infrastructure/k3s-quickstart.md). Codacy Self-hosted 17.x and earlier also run on [MicroK8s](https://microk8s.io/).
-   The [NGINX Ingress controller](https://github.com/kubernetes/ingress-nginx) must be installed and correctly set up in the cluster
-   The cluster must allow privileged pods, and every node must have an NFS client installed, such as the package `nfs-common` on Ubuntu. Each analysis worker pod runs an NFS server that the pods of the analysis tools mount.
-   The chart installs a security (seccomp) profile for the analysis tools on every node, using a DaemonSet that runs as root and writes to the kubelet's folder on the node. If your cluster's policies forbid that, read the `toolSeccompProfile` section of the chart's [`values.yaml`](https://github.com/codacy/chart/blob/sh-vnext/codacy/values.yaml) to install the profile yourself.

<!-- TODO: verify: add the vNext row to data/self-hosted-versions.yml at release. The preview runs on Kubernetes 1.34 (DigitalOcean) and k3s. vNext drops MicroK8s for k3s (decided 2026-12-17, Linear SH-29): give the vNext row's microk8s field "Not supported" and its sizing_values field "--values values-size-<your installation type>.yaml", and replace the MicroK8s notes on the configuration pages and the chart CI's MicroK8s install jobs. -->

{{ self_hosted_table("kubernetes", "microk8s") }}

### Cluster networking requirements

The cluster must be configured to accept and establish connections on the following ports:

|          | Service      | Protocol/Port | Notes                                                              |
| -------- | ------------ | ------------- | ------------------------------------------------------------------ |
| Inbound  | SSH          | TCP/22        | **Single node only** (k3s), to access the machine remotely.        |
| Inbound  | HTTP         | TCP/80        | Allow access to the Codacy website and API endpoints               |
| Inbound  | HTTPS        | TCP/443       | Allow access to the Codacy website and API endpoints               |
| Outbound | PostgreSQL   | TCP/5432      | Connection to the PostgreSQL DBMS                                  |
| Outbound | SMTP         | TCP/25        | Connection to your SMTP server                                     |
| Outbound | SMTPS        | TCP/465       | Connection to your SMTP server over TLS/SSL                        |
| Outbound | Docker Hub   | \*            | Connection to Docker Hub to download the required container images, also during analyses: [proactive SCA](configuration/proactive-sca.md) downloads the Trivy image before every scan |
| Outbound | Git provider | \*            | Connection to the ports required by your remote Git provider       |
| Outbound | Helm charts  | TCP/443       | **Machine running Helm only**, to download the Codacy chart from `github.com`, `charts.codacy.com`, `charts.rustfs.com`, and `raw.githubusercontent.com` |

### Cluster hardware requirements

The high-level architecture described in the next section is important in understanding how Codacy uses and allocates hardware resources. Below we also provide guidance on [resource provisioning for typical scenarios](#standard-cluster-provisioning).

For a custom hardware resource recommendation, please contact us at <mailto:support@codacy.com>.

#### Codacy architecture

You can look at Codacy as two groups of components:

-   The **"Platform"** contains the UI and other components important to treat and show results
-   The **"Analysis"** is the swarm of workers that run **between one and four** linters simultaneously, depending on factors such as the number of files or the programming languages used in your projects

![High-level Codacy architecture](images/codacy-architecture.svg)

Since all components are running on a cluster, you can increase the number of pod replicas in every deployment to give you more resilience and throughput, at a cost of increased resource usage.

The following is a simplified overview of how to calculate resource allocation for the group of components "Platform" and "Analysis", and for the nightly scans of your repositories' dependencies:

| Group of components                                                                    | vCPU                                         | Memory                                        |
| -------------------------------------------------------------------------------------- | -------------------------------------------- | --------------------------------------------- |
| Platform<br/>(1 pod replica per component)                                             | 4                                            | 14 GB                                         |
| Analysis<br/>(per concurrent analysis: 1 Analysis Worker pod with **up to** 4 linters) | 5<br/>(3 for Python, Go, or Java only)       | 12 GB<br/>(6 GB for Python, Go, or Java only) |
| Nightly dependency scans<br/>(per concurrent scan: 1 Analysis Worker pod with Trivy)   | 1.2                                          | 1.8 GB                                        |
| [DAST](configuration/dast.md), if you turn it on<br/>(per concurrent scan, up to 5: 1 ZAP job) | 1                                    | 2 GB                                          |

#### Standard cluster provisioning

As described in the section above, Codacy's architecture allows scaling the "Analysis" group of components, meaning that the resources needed for Codacy **depend mainly on the number of developers** whose commits and pull requests Codacy analyzes.

The chart includes a sizing profile for each installation type in the following table. A profile sets the maximum number of concurrent analyses, the nightly scans, and the pod replicas. Add the profile for your team's size after `values-production.yaml` when you install or upgrade Codacy, for example `--values chart/codacy/values-size-medium.yaml` as the last line of the `helm upgrade` command. You might need to adapt these numbers to your use case, as described in [scale as you grow](#scale-as-you-grow).

| Installation type                 | Developers      | Sizing profile                | Max. concurrent analysis              | Platform resources    | Analysis resources                         | **~ Total resources**                          |
| --------------------------------- | --------------- | ----------------------------- | ------------------------------------- | --------------------- | ------------------------------------------ | ---------------------------------------------- |
| Kubernetes<br/>Small Installation | 25 to 50        | `values-size-small.yaml`      | 2                                     | 4 vCPUs<br/>14 GB RAM | 10 vCPUs<br/>24 GB RAM                     | **14 vCPUs<br/>38 GB RAM**                     |
| Kubernetes<br/>Medium Installation | 100 to 500     | `values-size-medium.yaml`     | 4 to 20<br/>(8 in the profile)        | 6 vCPUs<br/>20 GB RAM | 20 to 100 vCPUs<br/>48 to 240 GB RAM       | **26 to 106 vCPUs<br/>68 to 260 GB RAM**       |
| Kubernetes<br/>Big Installation   | More than 500   | `values-size-large.yaml`      | 20+<br/>(4 more per 100 developers)   | 8 vCPUs<br/>26 GB RAM | 100+ vCPUs<br/>240+ GB RAM                 | **108+ vCPUs<br/>266+ GB RAM**                 |
| Single node (k3s)<br/>Trial       | Evaluation only | `values-size-evaluation.yaml` | 2                                     | 2 vCPUs<br/>6 GB RAM  | 4 vCPUs<br/>8 GB RAM                       | **8 vCPUs<br/>16 GB RAM**                      |

-   **Small Installation:** fits one machine running [k3s](infrastructure/k3s-quickstart.md) with 16 vCPUs and 48 GB, which leaves room for k3s itself (about 0.5 vCPU and 0.7 GB) and for spikes.
-   **Medium and Big Installations:** use a cluster whose nodes scale up and down with the load, such as a managed Kubernetes service with a cluster autoscaler. Kubernetes reserves the analysis resources only while analyses run, mostly during working hours.
-   **Trial:** sizes the components for one machine with 12 to 16 GB, to evaluate Codacy. It isn't meant for a team's daily use: with 2 concurrent analyses, the analysis tools take turns for memory.

The analysis resources are what Kubernetes reserves, not what the analyses typically use:

-   **Per concurrent analysis:** one Analysis Worker pod, with an NFS server alongside it, and up to 4 analysis tool pods at once.
-   **Per analysis tool:** Kubernetes reserves the memory that Codacy's tools catalog sets for each tool, from 0.05 GB to 6 GB. For example, ESLint, PMD, and Biome reserve 4 GB each, and Opengrep 2 GB. A tool pod waits until a node has that much free, so a node with less memory free runs the tools one or two at a time, and the analysis takes longer.
-   **Per organization:** one organization can use every concurrent analysis, and one repository half of them, so that a busy repository doesn't hold up the others.

#### Scale as you grow

The numbers in the table above follow these rules. Use them to size an installation between two profiles, or to grow one as your team grows. Set each value in a copy of the sizing profile, or in a values file that you add after the profile in the `helm upgrade` command: the last file wins.

-   **Concurrent analyses, for more developers:** one per 25 developers, and at least 2. Set both `global.workerManager.workers.config.genericMax` and `global.workerManager.workers.config.dedicatedMax` to that number. Each concurrent analysis adds the analysis resources in the [overview](#codacy-architecture), and up to 26 [PostgreSQL connections](#postgresql-hardware-requirements).
-   **Concurrent nightly scans, for more repositories:** one per 120 repositories, and at least 2. Set `global.workerManager.workers.config.scaMax` to that number. Codacy scans the dependencies of every repository each night, by default at 00:00 UTC ([you can change the time](configuration/proactive-sca.md#changing-the-schedule)), and runs this many scans at once. Each scan takes up to about 3 minutes, less for small repositories, so this finishes the scans within 6 hours. The scans run on the nodes that your analyses use during the day, so they need no extra nodes while `scaMax` is at most three times `genericMax`. Each concurrent scan also opens up to 26 PostgreSQL connections.
-   **Pod replicas, for more people using Codacy:** the profiles run 1, 2, or 3 replicas of `codacy-api`, `codacy-spa`, `portal`, `remote-provider-service`, `engine`, and `codacy-tools`. One more replica of each adds about 1 vCPU and 3.5 GB.
-   **Storage, for more repositories and history:** PostgreSQL and RustFS grow with your repositories and analyses, as described in the storage table below.

Three signs tell you that it's time to grow:

-   **Analyses wait in the queue during working hours:** the [Codacy / Analysis dashboard](configuration/monitoring.md#reading-the-codacy-analysis-dashboard) shows the analysis queue. Raise the concurrent analyses and add nodes for them.
-   **Nightly scans are still running when the working day starts:** the analysis queue isn't empty in the morning. Raise the concurrent nightly scans.
-   **Analysis tool pods stay `Pending` for minutes:** the nodes don't have the free memory that the tools reserve. Add nodes, or larger ones.

<!-- TODO: verify: the rules assume 3 analyses per developer per working day, 15% of them in the peak hour, about 4 minutes per analysis, and 2 repositories per developer (Linear SH-29); check them against real customers with Solutions Engineering. Analysis time moves the analysis rows most. Tool reservations come from the tools catalog in codacy-tools, and the 26 connections from the worker's database pools (analysis 10, codacy 6, metrics 5, results 5), Dec 2026. "One organization can use every concurrent analysis" comes from worker-manager-sh 3.3.0 with codacy.workers.share, which the chart sets (Linear SH-80); tested on dev on 17 Dec 2026. Measured on the vNext dev cluster (DigitalOcean, 7 to 17 Dec 2026): the platform with one replica each used 1.5 vCPUs and 11 GB typically, 3.4 vCPUs and 14 GB at peak, with 6 Git providers and the bundled PostgreSQL; the chart requests 2.4 vCPUs and 9.8 GB (small), 3.1 and 13.2 (medium), 3.9 and 16.7 (large). Nightly scans took 2 to 3 minutes each with 34 at once (scaMax 125), and 0.5 minutes (median, 1.5 at most) with 2 at once, on the night of 18 Dec 2026: 34 repositories in 12 minutes, without PostgreSQL refusing connections (Linear SH-25). Dev's repositories are small, so its analyses took 1 minute (median); the 4 tools at once per analysis is 17.x's figure. The trial row is the development rig (6 vCPUs, 12 GiB, k3s) plus headroom. -->

The storage requirements recommended on the following table **depend mainly on the number of repositories** that Codacy will be analyzing and should be used as a guideline to determine your installation requirements.

| Component  | Bundled in the chart?        | **Minimum recommended** |
| ---------- | ---------------------------- | ----------------------- |
| Node disk, on each node | No                  | **100 GB**              |
| RabbitMQ   | Yes                          | **8 GB**                |
| RustFS     | Yes                          | **40 GB**               |
| PostgreSQL | No (external DB recommended) | **500 GB+**             |

-   **Node disk:** each node keeps the images of the analysis tools, which it downloads the first time an analysis on that node needs each tool, and the files of the analyses running on it. Each analysis worker serves its repository's files to the analysis tools from the node's own disk, so Codacy no longer needs a shared NFS volume.
-   **RustFS:** the chart bundles [RustFS](https://rustfs.com/), an S3-compatible object storage, where Codacy keeps analysis data, logs, and support bundles. Logs expire after 7 days and support bundles after 14 days, but analysis data doesn't expire yet, so the volume grows with the number of repositories and analyses.
-   **RabbitMQ:** the chart bundles [RabbitMQ](https://www.rabbitmq.com/) 4.2, the message broker that Codacy's services use to hand work to each other, as one node with a volume of its own. To use your own broker instead, set `global.rabbitmq.create` to `false`, and `global.rabbitmq.host`, `port`, `rabbitmqUsername`, and `rabbitmqPassword` to your broker. Your broker needs the [delayed message exchange plugin](https://github.com/rabbitmq/rabbitmq-delayed-message-exchange) release for its version, because Codacy's services schedule their retries with it. On RabbitMQ 4.2, keep the `khepri_db` feature flag off: with it on, the plugin drops every delayed message that Codacy's services send.

<!-- TODO: verify: only RabbitMQ 4.2.9 with Khepri off (the chart's bundled broker, codacy/rabbitmq-sh) is tested. The plugin also has a release for 3.13; RabbitMQ 4.3 and later can't run it (SH-30). -->

<!-- TODO: verify: 100 GB of node disk is an estimate. On the vNext dev cluster, after analyzing three repositories, each node held 6 to 12 GB of images (Kubernetes reports at most 50 images per node); the full set of tool images hasn't been measured. RustFS held 1.2 GB and RabbitMQ 0.5 GB after a week. Object storage retention is tracked in Linear SH-55. -->
<!-- TODO: verify: upgrades from 17.x leave the listener's NFS provisioner volume (data-listener-nfsserverprovisioner-0) unused; say so in the upgrade guide. -->

!!! note
    Please note that due to the way Codacy works, a small number of pods will run in privileged mode with the `CAP_SYS_ADMIN` capability. This is required to allow the Worker pods to serve NFS shares to be mounted by the pods running the static code analysis tools.

## PostgreSQL server setup

Codacy requires a database server to persist data that must satisfy the following requirements:

-   The infrastructure hosting the database server must be provisioned with the hardware requirements described below
-   The DBMS server must be [PostgreSQL](https://www.postgresql.org/), at a version that your Codacy Self-hosted version supports
-   The PostgreSQL server must be configured to accept connections from the cluster
-   The Codacy databases and a dedicated user must be created using the instructions below
-   coverage-service needs a second PostgreSQL server for its own database, as described in [step 6](#preparing-postgresql-for-codacy) below

<!-- TODO: verify: the vNext preview runs on PostgreSQL 16 (local rig) and 17 (DigitalOcean). Add the supported range to data/self-hosted-versions.yml at release. -->

{{ self_hosted_table("postgresql") }}

!!! important
    Google, the developer of Kubernetes, [doesn't recommend running database servers on your cluster](https://cloud.google.com/blog/products/databases/to-run-or-not-to-run-a-database-on-kubernetes-what-to-consider). As such, consider using a managed solution like Amazon RDS or Google Cloud SQL, or running the PostgreSQL server on a dedicated virtual machine.

    We recommend that you use a managed solution to reduce maintenance and configuration costs of the PostgreSQL server. The main cloud providers all have this service that you can use, for example:

    -   [Amazon RDS for PostgreSQL](https://aws.amazon.com/rds/postgresql/resources/) or [Amazon Aurora PostgreSQL-Compatible Edition](https://aws.amazon.com/rds/aurora/postgresql-features/)
    -   [Azure Database for PostgreSQL](https://docs.microsoft.com/en-us/azure/postgresql/)
    -   [Google Cloud SQL for PostgreSQL](https://cloud.google.com/sql/docs/postgres)
    -   [Digital Ocean Managed Databases](https://www.digitalocean.com/products/managed-databases-postgresql/)



### PostgreSQL hardware requirements

The following are the minimum specifications recommended for provisioning the PostgreSQL server, for each [installation type](#standard-cluster-provisioning):

| Installation type   | vCPUs | Memory | Storage | Max. concurrent connections          |
| ------------------- | ----- | ------ | ------- | ------------------------------------ |
| Small Installation  | 4     | 8 GB   | 500 GB+ | 400                                  |
| Medium Installation | 8     | 32 GB  | 500 GB+ | 500 to 1,000                         |
| Big Installation    | 16    | 64 GB  | 500 GB+ | 1,000+, through a connection pooler  |

Codacy's services keep about 170 connections open with one replica each, and each concurrent analysis or nightly scan opens up to 26 more. Set the server's `max_connections` to at least 170, plus 26 for every analysis and nightly scan that can run at once.

<!-- TODO: verify: 172 connections at rest measured on the vNext dev cluster (one replica each, 6 Git providers, Dec 2026); with 34 nightly scans at once its server (max_connections 300) refused connections every night. The Medium and Big figures are estimates. A connection pooler such as PgBouncer isn't tested with Codacy yet, and smaller worker pools are the other option (Linear SH-30). -->

### Preparing PostgreSQL for Codacy

Before installing Codacy you must create a set of databases that will be used by Codacy to persist data. We also recommend that you create a dedicated user for Codacy, with access permissions only to the databases that are specific to Codacy:

1.  Connect to the PostgreSQL server as a database admin user. For example, using the `psql` command line client:

    ```bash
    psql -U postgres -h <PostgreSQL server hostname>
    ```

2.  Create the dedicated user that Codacy will use to connect to PostgreSQL. Make sure that you change the username and password to suit your security needs:

    ```sql
    CREATE USER codacy WITH PASSWORD 'codacy';
    ALTER ROLE codacy WITH CREATEDB;
    ```

    Take note of the username and password you define, as you will require them later to configure the connection from Codacy to the PostgreSQL server.

    `CREATEDB` lets Codacy create the databases of services added in later versions when you upgrade. Some managed services, such as DigitalOcean, don't give it to regular users: there, an admin user creates every database in step 4.

3.  Make sure that you can connect to the PostgreSQL database using the newly created user. For example, using the `psql` command line client:

    ```bash
    psql -U codacy -d postgres -h <PostgreSQL server hostname>
    ```

    If your server has no `postgres` database, connect to one that exists instead, such as `defaultdb` on DigitalOcean.

4.  Create the databases required by Codacy:

    ```sql
    CREATE DATABASE accounts WITH OWNER=codacy;
    CREATE DATABASE analysis WITH OWNER=codacy;
    CREATE DATABASE results WITH OWNER=codacy;
    CREATE DATABASE metrics WITH OWNER=codacy;
    CREATE DATABASE filestore WITH OWNER=codacy;
    CREATE DATABASE jobs WITH OWNER=codacy;
    CREATE DATABASE listener WITH OWNER=codacy;
    CREATE DATABASE seat WITH OWNER=codacy;
    CREATE DATABASE metricsaggregation WITH OWNER=codacy;
    CREATE DATABASE itemsdb WITH OWNER=codacy;
    CREATE DATABASE dependenciesdb WITH OWNER=codacy;
    CREATE DATABASE activeanalysisconfigdb WITH OWNER=codacy;
    CREATE DATABASE aiinventory WITH OWNER=codacy;
    CREATE DATABASE outboundhooks WITH OWNER=codacy;
    CREATE DATABASE codacytoolsdb WITH OWNER=codacy;
    ```

    If the `codacy` user has `CREATEDB`, you only need to create the first seven databases. When you install or upgrade, Codacy creates the others that are missing.

    The `codacy` user must own every database: on PostgreSQL 15 and later, the database migrations otherwise fail with `permission denied for schema public`. To fix a database that another user created, run `ALTER DATABASE <database name> OWNER TO codacy;`.

    The last eight databases belong to the services added in this version:

    -   **`seat`:** seat-service, which counts the users that your license covers.
    -   **`metricsaggregation`:** metrics-aggregation-service, which computes the metrics of the organization dashboards.
    -   **`itemsdb`, `dependenciesdb`, and `activeanalysisconfigdb`:** srm-service, which keeps the security findings and dependencies.
    -   **`aiinventory`:** ai-inventory-service, which keeps the AI usage that Codacy detects in your repositories.
    -   **`outboundhooks`:** outbound-hooks-service, which sends your [webhooks](configuration/webhooks.md).
    -   **`codacytoolsdb`:** codacy-tools, which keeps the catalog of analysis tools and their patterns.

    These services connect to the server and with the credentials of `global.defaultdb` in your `values-production.yaml`. To put one of their databases on another server, set `host`, `service.port`, `postgresqlUsername`, `postgresqlPassword`, or `postgresqlDatabase` under its key in `global`: `seatdb`, `metricsaggregationdb`, `itemsdb`, `dependenciesdb`, `activeanalysisconfigdb`, `aiinventorydb`, `outboundhooksdb`, or `codacytoolsdb`.

5.  Prepare the server for metrics-aggregation-service, which partitions its tables with the [`pg_partman`](https://github.com/pgpartman/pg_partman) extension and runs their maintenance with [`pg_cron`](https://github.com/citusdata/pg_cron):

    1.  Install both extensions on the PostgreSQL server. Managed services such as Amazon RDS include them.

    2.  Load `pg_cron` when PostgreSQL starts, set it to run its jobs in the `metricsaggregation` database, and run the jobs in background workers. Add these settings to `postgresql.conf`, or to your managed service's parameters, and restart PostgreSQL:

        ```text
        shared_preload_libraries = 'pg_cron'
        cron.database_name = 'metricsaggregation'
        cron.use_background_workers = on
        max_worker_processes = 20
        ```

        Without background workers, `pg_cron` logs in to `localhost` as the `codacy` user for each job. If your server requires a password there, every job fails and partitions stop being maintained, with no error outside the `cron.job_run_details` table.

    3.  The service's database migrations create both extensions as the `codacy` user, so that user must be allowed to create them. `pg_partman` only needs `codacy` to own the database, but only a superuser can create `pg_cron`. On a server that you manage yourself, make `codacy` a superuser with `ALTER ROLE codacy SUPERUSER;`. On Amazon RDS, grant it the `rds_superuser` role.

    <!-- TODO: verify: metrics-aggregation-service-sh's migrations run `CREATE EXTENSION pg_cron` (V5, without IF NOT EXISTS) and `ALTER EXTENSION pg_partman UPDATE TO '5.2.4'` (V13) as codacy. An admin can't create the extensions beforehand (V5 then fails), and a server whose pg_partman is newer than 5.2.4 fails V13. Fix the migrations in the fork, then document the admin route and the pg_partman versions that work, and drop the superuser requirement. Ran on one self-managed test install (PostgreSQL 18, pg_partman 5.2.4 built from source, codacy a superuser) on 13 Dec 2026; its pg_cron jobs failed until background workers were on. -->

    The day after you install Codacy, check that the jobs ran. In the `metricsaggregation` database, every row of this query should say `succeeded`:

    ```sql
    SELECT jobid, status, count(*) FROM cron.job_run_details
    WHERE start_time > now() - interval '1 day' GROUP BY 1, 2;
    ```

    pg_cron runs its jobs in one database per server. If you already use it for another database on the same server, put `metricsaggregation` on a server of its own by setting `global.metricsaggregationdb`.

6.  Prepare a second PostgreSQL server for coverage-service, which stores your coverage reports. Its database migrations also create `pg_cron` and schedule jobs with it, so its database can't share the server above, where `pg_cron` belongs to `metricsaggregation`:

    1.  Set up the second server as in steps 1 to 3, with the `pg_partman` and `pg_cron` extensions as in step 5, but with `pg_cron` running its jobs in the `coveragedb` database:

        ```text
        shared_preload_libraries = 'pg_cron'
        cron.database_name = 'coveragedb'
        cron.use_background_workers = on
        max_worker_processes = 20
        ```

    2.  If the `codacy` user has `CREATEDB` on the second server, Codacy creates the database when you install. Otherwise, create it:

        ```sql
        CREATE DATABASE coveragedb WITH OWNER=codacy;
        ```

    3.  Set the second server's address and the `codacy` user's credentials under `global.coveragedb` in your `values-production.yaml`. Without them, the installation stops with a message that asks for them.

    <!-- TODO: verify: the hardware the second server needs. Coverage was tested on PostgreSQL 17 with pg_partman 5.2.4 (the chart's bundled server, codacy/postgres-sh) only. SH-53 decides whether coverage can share the main server before the release; this step then becomes optional. -->
