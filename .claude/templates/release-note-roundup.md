---
rss_title: Codacy release notes RSS feed
rss_href: /feed_rss_created.xml
description: Release notes for Codacy Cloud from <Month D> to <Month D, YYYY>.
Codacy_tools_version_old: https://github.com/codacy/codacy-tools/releases/tag/<previous roundup's new tag, if it's a release tag>
Codacy_tools_version_new: https://github.com/codacy/codacy-tools/releases/tag/<last release tag in production by the window's last day, such as 9.12.8>
---

<!--
TWO-WEEK CLOUD ROUNDUP TEMPLATE
Workflow: .claude/skills/docs-release-note/SKILL.md, sections 1 to 6.
Reference example: the most recent cloud-YYYY-MM-DD.md in docs/release-notes/cloud/.

FILENAME: cloud-YYYY-MM-DD.md, dated the last day of the window.
THREE FILES CHANGE: this page, a bullet in docs/release-notes/index.md, and the nav: entry in
mkdocs.yml, both newest first. The index link text is this page's H1.

Every section but the title is optional: keep it only when something shipped in it,
and delete the rest, heading included. Delete these comments before saving the real page.
-->

# <Main feature> and <second feature> – <Month D, YYYY>

<One or two sentences, about 35 words: what's new in this release, naming the features.>

<!-- TODO: screenshot of <the main feature: the screen to capture, and where in the product>. The reviewer takes it in codacy-acme. -->

## <First feature>

<!--
40 to 80 words, no bullets. First sentence: what you can now do. Then a concrete example
or how to start. End with a docs link: "Learn more in [Page title](../../path.md)."
-->

## <Second feature>

<!-- Same shape, no screenshot. One section per finished project, most valuable first. -->

## Improvements

<!-- One sentence each, area in bold, sorted by area. CLI, extension and skill bullets end with the version to update to. -->

-   **<Area>:** <What works better now.>
-   **<Area>:** <What you can now do.> Update to <Codacy Analysis CLI X.Y.Z>.

## Fixes

-   **<Area>:** <What was broken and now works.>

## Tool versions

-   **<Tool>** has a new version: <new> (updated from <old>)

??? neutral "Unchanged tools (<count>)"

    -   **<Tool>**: <version>

If you have any questions or need help, please contact <mailto:support@codacy.com>.
