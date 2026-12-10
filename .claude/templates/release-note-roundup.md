---
rss_title: Codacy release notes RSS feed
rss_href: /feed_rss_created.xml
description: Release notes for Codacy Cloud from <Month D> to <Month D, YYYY>.
Codacy_tools_version_old: https://github.com/codacy/codacy-tools/releases/tag/<previous roundup's new tag>
Codacy_tools_version_new: https://github.com/codacy/codacy-tools/releases/tag/<last tag on or before the window's last day>
---

<!--
TWO-WEEK CLOUD ROUNDUP TEMPLATE
Workflow: .claude/skills/docs-release-note/SKILL.md, sections 1 to 6.
Reference example: the most recent cloud-YYYY-MM-DD.md in docs/release-notes/cloud/.

FILENAME: cloud-YYYY-MM-DD.md, dated the last day of the window.
THREE FILES CHANGE: this page, a bullet in docs/release-notes/index.md, and the nav: entry in
mkdocs.yml, both newest first. The index link text is this page's H1.

Sections marked OPTIONAL appear only when something shipped in them. Delete the rest,
heading included. Delete these comments before saving the real page.
-->

# <What users can now do, in a few words> – <Month D, YYYY>

These release notes cover the Codacy Cloud updates from <Month D> to <Month D, YYYY>.

📢 [Visit the Codacy roadmap](https://roadmap.codacy.com) and <span class="skip-vale">let us know</span> your feedback on both new and planned product updates!

## <The headline change, as a benefit>

<!--
Two or three sentences, first person: what users can now do and why it helps them.
If it has several parts, a short nested list is fine here, and only here.
Then what to do to use it, if anything, and a link to the docs page.
-->

![<What the image shows>](../images/<YYYY-MM-DD>-<slug>.png)

<!-- OPTIONAL: only when a second feature is too big for one bullet. -->
## More new features

-   **<Benefit in a few words>:** <What users can now do. Link to the docs page.>

## Improvements and fixes

<!--
One bullet per thing users get, not per release or ticket. Merge fixes to the same area.
Order: product changes, then analyzers, then the CLIs, IDE extensions and Codacy Skills.
CLI, extension and skill bullets end with the version to update to.
-->

-   **<Benefit in a few words>:** <What's better or fixed, from the user's side.>

-   **<Benefit>:** <What users can now do from the terminal, editor or agent.> Update to <Codacy Analysis CLI X.Y.Z>.

## Tool versions

-   **<Tool>** has a new version: <new> (updated from <old>)

??? note "Unchanged tools (<count>)"

    -   **<Tool>**: <version>

If you have any questions or need help, please contact <mailto:support@codacy.com>.
