# Reports

The **Reports** tab of Security and risk management has two reports:

-   [Overview](#overview): how many security findings are open in your organization, by severity, scan type, and repository, and whether that number is going up or down.
-   [Remediation](#remediation-report): how fast your organization fixes findings of each severity against your SLAs, and how many are overdue right now.

To open the Reports tab, select an organization from the top navigation bar and select **Security and risk** on the left navigation sidebar. The **Overview** report opens by default. To switch reports, select **Overview** or **Remediation** at the top of the tab.

!!! info "Reports are available on paid plans and during a trial. The **Findings** tab is available on every plan."

## Overview {: id="overview"}

The **Overview** report shows how many security findings are open in your organization, where they are, and whether that number is going up or down. Use it to decide which severities, scan types, and repositories to work on first, and to show stakeholders how your security posture changes over time.

![Security and risk management Overview report](images/security-risk-management-overview.png)

The report reads from top to bottom:

-   [Open findings](#open-findings-overview) and [SLA status](#sla-status): how many findings are open right now.
-   [Open findings by severity](#open-findings-by-severity), [Open findings by scan type](#scan-types-distribution), and [Repositories with the most open findings](#top-10-high-risk-repositories): where those findings are.
-   [Open findings over time by severity](#open-findings-history), [New vs fixed](#activity-history), and [Unignored vs ignored](#unignored-vs-ignored): how they change over time.

### Filter and select what the report shows {: id="overview-filters"}

To limit the whole report to part of your organization, use the filters above it: **Segments** and **Repositories**.
!!! info "Check out how to [enable and configure **Segments**](../organizations/segments.md#enabling-segments)"

To look closer at one part of the data, click it in a panel. A selection filters only the panels that come after it, so you can narrow the report step by step:

1.  Click one or more severities in **Open findings by severity**. The scan type panel, the trend charts, and the repositories list show only findings of those severities.
1.  Click one or more scan types in **Open findings by scan type**. The trend charts and the repositories list show only findings of those scan types.
1.  Click a bar in **New vs fixed** or **Unignored vs ignored**. The repositories list ranks repositories by that count for that week or month.

Each selection appears as a label in the titles of the panels it filters. To remove a selection, click **Clear selection** next to the title of the panel where you made it. Selecting every value of a panel is the same as selecting none.

To copy the data behind a panel, open the options menu in its top right-hand corner and select **Copy values as CSV** or **Copy values as JSON**.

### Open findings {: id="open-findings-overview"}

The **Open findings** panel shows how many security findings are open in your organization right now, and how much that number changed since the previous week.

To see these findings, hover over the number and click **Check findings**. The **Findings** page opens with the same repositories selected.

### SLA status {: id="sla-status"}

The **SLA status** panel splits your open findings by how close they are to their [deadline](findings.md#item-configurable-deadlines):

-   **Overdue:** the deadline has passed.
-   **Due soon:** fewer than 15 days to the deadline.
-   **On track:** 15 days or more to the deadline.

Each status shows its share of your open findings. To see the findings with a status, hover over its number and click **Check findings**.

### Open findings by severity {: id="open-findings-by-severity"}

The **Open findings by severity** panel shows how many open findings you have of each severity (Critical, High, Medium, and Low), and how each count changed since the previous week.

### Open findings by scan type {: id="scan-types-distribution"}

The **Open findings by scan type** panel shows how many open findings each scan type detected, such as **Code security**, **Dependencies**, or **Exposed secrets**, and how each count changed since the previous week. When you select severities, the panel counts only findings of those severities.

The panel can also show these rows:

-   **Not attributed:** open findings that have no scan type. You can't select this row.
-   **Not in your plan:** a scan type your organization doesn't have. Click **Upgrade** to see how to add it.

### Open findings over time by severity {: id="open-findings-history"}

The **Open findings over time by severity** chart shows the average number of open findings in each week, split by severity. For **Last 3 years** and **Max**, each point is the average for a month.

![Open findings over time by severity chart](images/security-risk-management-overview-over-time.png)

To change the period, use the drop-down in the top right-hand corner of the chart: **Last 30 days**, **Last 90 days**, **Last 6 months**, **Last 12 months**, **Last 3 years**, or **Max**. The period applies to all three trend charts. Periods longer than the data Codacy has collected for your organization aren't available.

To see the values for one week or month in all three trend charts, hover over it.

### New vs fixed {: id="activity-history"}

The **New vs fixed** chart shows how many findings Codacy detected and how many were fixed each week. New findings sit above the line and fixed findings below it, so a week where more findings were fixed than detected shows a longer bar below the line. The totals for the period are under the chart title.

To see which repositories had the most new or fixed findings in a week or month, click its bar.

### Unignored vs ignored {: id="unignored-vs-ignored"}

The **Unignored vs ignored** chart shows how many findings were [ignored](findings.md#ignoring-findings) and unignored each week, with the totals for the period under the chart title. Ignored findings don't count as open, so a week with many ignored findings can explain a drop in the other charts.

To see which repositories had the most ignored or unignored findings in a week or month, click its bar.

### Repositories with the most open findings {: id="top-10-high-risk-repositories"}

The **Repositories with the most open findings** list shows the 14 repositories with the most open findings, and how each count changed since the previous week. It follows every selection you make on the report. When you select a bar in a trend chart, the list ranks repositories by that count instead.

To see a repository's findings, click the repository. The **Findings** page opens with that repository and your severity and scan type selections.

!!! note
    The list may show fewer repositories if fewer have open findings, or if some repositories are hidden because you don't have permission to see them.

## Remediation report {: id="remediation-report"}

The **Remediation report** shows, for each finding severity, how fast your organization closes findings compared with your [SLAs](findings.md#item-configurable-deadlines), what share of them closed on time, and how many are overdue right now. Use it to show auditors and stakeholders that your team fixes security findings within the deadlines it agreed to.

To open the report, select an organization from the top navigation bar, select **Security and risk** on the left navigation sidebar, open the **Reports** tab, and select **Remediation**.

<!-- TODO: verify — add a screenshot of the Remediation report (images/security-risk-management-remediation-report.png) once OD-958 ships the final layout -->

The report has one panel per severity: Critical, High, Medium, and Low. There's no combined figure for all severities, because each severity has its own SLA to compare against.

To configure the SLAs the report uses, click **Configure SLAs** in the top right-hand corner of the report. This opens the same settings as [customizing deadlines](findings.md#item-configurable-deadlines) on the Findings page.

### What the report counts {: id="remediation-report-rules"}

Every figure in the report follows these rules:

-   **Last 90 days:** The mean time to remediate, the on-time share, and the trend use findings closed in the last 90 days. The **Open backlog today** section uses findings that are open now, whenever they were created.
-   **Today's SLAs:** Codacy compares every finding against the SLA set for its severity today, not the SLA in force when the finding closed. If your organization never saved its own SLAs, the report uses the [Codacy default deadlines](findings.md#item-severities-and-deadlines).
-   **Ignored findings aren't counted:** A finding that's ignored when you open the report counts neither as closed nor as open, whatever the reason it was ignored. This applies even if the finding closed before it was ignored.
-   **The clock starts when Codacy creates the finding:** Codacy measures time from the moment it opened the finding, not from a date in the source, such as the creation date of a Jira issue. This is the same rule that sets each finding's deadline.
-   **Every source counts:** Findings from Codacy analysis, Jira, penetration testing, app scanning, and container scanning all count, as on the [Overview](#overview).
-   **No minimum time:** Findings closed less than a day after Codacy opened them count like any other.

!!! important
    Changing an SLA changes past results. Because the report compares every closed finding against today's SLAs, editing an SLA recalculates the on-time share and the **Within SLA** or **Over SLA** status for the whole 90 days.

### Closed in the last 90 days {: id="remediation-report-closed"}

The top of each panel describes the findings of that severity that closed in the last 90 days:

-   **Within SLA or Over SLA:** **Within SLA** when the mean time to remediate is at or under the severity's SLA, **Over SLA** when it's above.
-   **Mean time to remediate:** The average number of days between the moment Codacy opened a finding and the moment it closed. The bar shows the mean against a marker for the SLA, blue at or under the SLA and red above it.
-   **Trend icon:** Whether findings of this severity are getting slower or faster to close over the 90 days. See [how the trend is calculated](#remediation-report-trend).
-   **On time:** The share of closed findings that closed no later than their deadline, followed by the counts it's based on, for example **2,404 of 3,343 closed**.

If no findings of a severity closed in the last 90 days, its panel says so and still shows the SLA and the open backlog.

### Mean by week {: id="remediation-report-weekly"}

The chart in each panel shows the mean time to remediate for each week of the last 90 days as a line, against a dashed line for the SLA. Behind the line, bars show how many findings closed that week, split into closed on time and closed late. A week where your team closes many old findings then reads as a spike in closes, not as a sudden slowdown.

To see a week's mean, SLA, closes on time and late, and share on time, hover over the chart.

Weeks start on Monday. The first and last weeks of the 90 days are partial and labeled with their dates.

The four charts share one axis, so the SLA lines sit at their true heights and you can compare severities directly. When one severity is much slower than the others, the axis switches to a square root scale so the other charts stay readable. Hover over a week to see the exact number of days.

### How the 90-day trend is calculated {: id="remediation-report-trend"}

The trend icon next to the mean time to remediate compares the start and the end of the 90 days, without letting a single week set the direction:

1.  Codacy takes the mean time to remediate of each complete week in the 90 days. The current week is left out because it isn't over yet, and weeks with no closed findings are skipped.
1.  It fits a straight line through the weekly means, weighting each week by how many findings closed in it. A week with 200 closes counts more than a week with 2.
1.  It compares the line's value at the first complete week with its value at the last one.

The icon then shows one of three directions:

| Icon | Trend | When |
|------|-------|------|
| Red arrow up | Slower | The end of the line is higher than the start |
| Green arrow down | Faster | The end of the line is lower than the start |
| Grey arrow right | Steady | Start and end differ by less than 10% of the SLA or less than 1 day, whichever is larger |

To see the trend and both ends of the line in days, for example **From 8 → 56 days**, hover over the icon.

The icon doesn't show when:

-   Fewer than 5 findings of that severity closed in the last 90 days.
-   Fewer than 3 findings closed in either the older or the newer half of the 90 days. With so few closes at one end, a single finding would set the direction.
-   The weekly history is still loading or failed to load.

### Open backlog today {: id="remediation-report-backlog"}

The bottom of each panel describes the findings of that severity that are open now, so a good closing record can't hide findings nobody is working on:

-   **Overdue:** Open findings past their deadline. This is the same rule as the **Overdue** [finding status](findings.md#item-statuses).
-   **90+ days late, 30-90 days late, 1-30 days late:** The overdue findings, split by how many days each one is past its deadline. Days late count from the deadline, not from when Codacy opened the finding: a High finding opened 161 days ago with a 20-day SLA is 141 days late. A finding exactly 30 days late counts under **1-30 days late**, and one exactly 90 days late under **30-90 days late**.
-   **Due soon and On track:** Open findings that aren't overdue yet, using the same [finding statuses](findings.md#item-statuses) as the rest of Security and risk management.

To see the overdue findings of a severity, click **Open in Findings**. The Findings page opens filtered by that severity, the **Overdue** status, and the report's filters.

### Filter the report {: id="remediation-report-filters"}

To narrow the report, use the **Segments**, **Repositories**, and **Scan types** filters above the report. The filters apply to every figure, the trend included, and carry over to **Open in Findings**.

The filters are kept in the page URL, so you can share a filtered report by copying the link.
