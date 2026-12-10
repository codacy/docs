---
name: docs-release-note
description: Write a Codacy release note for something that has shipped. Covers the two-week Cloud roundup ("write the release note", "what shipped since the last release note", "draft this fortnight's release notes"), a single-topic note ("announce that X shipped"), and Self-hosted releases. Release notes have their own filename convention and their own voice, and they need three edits rather than one; the third edit is the one people forget and no check catches. The roundup also needs a sweep of Linear, the CLIs, the IDE extensions, the skills and the analyzer tools, with every item's go-live date checked against the window. It can run unattended, for example as a scheduled cloud task, and then ends in a draft pull request with a checklist of what a person must still do.
---

# Writing a release note

Three things make release notes different from every other page in the repo:

-   **The filename is date-based**, not title-based.
-   **The voice is a deliberate exception** to the house style.
-   **Registering the note takes three edits** instead of one. Get the third wrong and the note is absent from the page readers browse, and nothing warns anyone.

Read [`.claude/reference/voice.md`](../../reference/voice.md), specifically the release-notes exception, before writing.

There are three kinds of note. Pick one first:

| Kind | When | Filename |
|---|---|---|
| **Cloud roundup** | Every two weeks: everything that shipped to Codacy Cloud since the last roundup | `docs/release-notes/cloud/cloud-YYYY-MM-DD.md`, dated the last day of the window |
| **Single-topic Cloud note** | One change that needs its own page: a breaking change, a migration, a new tool, something users must act on | `docs/release-notes/cloud/cloud-YYYY-MM-<slug>.md` |
| **Self-hosted release** | A new Self-hosted version | `docs/release-notes/self-hosted/self-hosted-vX.Y.Z.md`. Start from `docs-self-hosted-version`, which hands back here for the note |

Until November 2026, roundups were monthly and named `cloud-YYYY-MM.md`. Leave those as they are.

Sections 1 to 3 are for the roundup. A single-topic or Self-hosted note skips to [section 4](#4-write-the-page) and uses [`.claude/templates/release-note.md`](../../templates/release-note.md).

## 1. Set the window

The roundup covers **the day after the previous roundup's window ended, up to and including the day before you run it.**

-   **Find the previous roundup.** It's the newest `cloud-YYYY-MM-DD.md`, or `cloud-2026-11.md` for the first one. Its filename date is the last day it covered; a monthly note covered up to the month's last day. Don't add the dates to the front matter: Vale reads them as number ranges.
-   **State the window in the first line of your handoff**, for example "1–13 December 2026". Every inclusion decision below is made against it.
-   **Read the previous roundup in full.** You need it to avoid repeating items, to pick up items it missed, and to take its last analyzer tools tag as your starting point.

## 2. Collect what shipped

Go through every source below. For each candidate, write down the go-live date and its evidence before deciding anything. Most mistakes in past roundups were items that merged in one window and reached users in another.

### Where to look

| Area | Source | How |
|---|---|---|
| Codacy Cloud features | Linear projects in the Odin, TCE and Tarot teams set to **Completed** in the window. Project milestones don't count | `list_projects`, then the project's issues |
| Codacy Cloud fixes and improvements | Linear issues **completed** in the window in the Odin (OD), TCE and Tarot (TAR) teams, bugs included. Tarot owns most analyzer tool fixes | `list_issues` with `completedAt`, then `get_issue` with `stateHistory` and `attachments` |
| Codacy Analysis CLI | npm `@codacy/analysis-cli` and the `codacy/analysis-cli` releases | `npm view @codacy/analysis-cli time --json` |
| Codacy Cloud CLI | npm `@codacy/codacy-cloud-cli` and the `codacy/codacy-cloud-cli` releases | `npm view @codacy/codacy-cloud-cli time --json` |
| IDE extensions | `codacy/codacy-vscode-extension` and `codacy/codacy-intellij-extension` releases and changelogs | `gh release list -R <repo>` |
| Codacy MCP server | `codacy/codacy-mcp-server` releases | `gh release list -R <repo>` |
| Codacy Skills | `codacy/codacy-skills`: new skills and user-visible changes to existing ones | `gh api "repos/codacy/codacy-skills/commits?since=<start>"` |
| Analyzer tools | `codacy/codacy-tools` tags, from the previous roundup's `Codacy_tools_version_new` to the last tag on or before the window's end | `docker-list.txt` at each tag, then the real tool version in each changed image's repository. See **Tool versions** in section 4 |
| Confirmation | Slack: the product showcase, design-system updates, `#team-success` | Search for "released", "live", or the feature name |

Some service repositories are private, and the GitHub token may not read them. Then use the Linear state history and the PR attachments on the issue as evidence, and say so in the handoff.

### Projects decide what's in

**An item that belongs to a Linear project goes in only once that project is set to Completed.** Until then, leave it out, even if its issue is Done and live: the project isn't finished, so the change may still grow or move. When the project completes, include all its user-facing work, including issues that went live in earlier windows.

-   **Check the project of every candidate issue** with `get_issue` (field `project`), then the project's status with `get_project`. Only `Completed` counts. Milestones don't.
-   **A project that isn't Completed but has no open issues left** may just not have been closed yet. Leave its items out, and name the project in the handoff so someone can close it in Linear.
-   **Issues with no project** are judged on their own, by the rules below. These are mostly bugs and support fixes.
-   **Releases without a Linear issue** (CLI, extension and tool image releases): find the issue behind each change from the PR title, branch or body. If it belongs to a project that isn't completed, leave it out. If there's no issue at all, judge it on its own.
-   **List what you left out for this reason** in the handoff, grouped by project, so it's easy to pick up when the project completes.

### Deciding whether it shipped in the window

-   **It counts from when users could use it**, not from when it merged. In Linear, that's the move to **Staging / Prod** or **Done**, whichever came first once the code reached production. A CLI or extension counts from its publish date on npm or the marketplace.
-   **Behind a feature flag that's off for customers?** It hasn't shipped. It goes in the roundup in which the flag is turned on.
-   **Went live after the window ends?** It belongs to the next roundup, even if the Linear issue closed inside the window. Check CLI and extension release dates especially: they're easy to pull forward by mistake.
-   **Went live in an earlier window but isn't in any note?** Include it, and say so in the handoff. Check the previous roundup first, so it isn't there twice.
-   **Not sure?** Look for a second source: a Slack announcement, a docs PR, a release tag. If you still can't tell, keep the item with `<!-- TODO: verify go-live date -->` and list it in the handoff. Don't guess.

### Keeping only what users notice

Every item must say what a Codacy user sees, can now do, or no longer runs into. Drop:

-   Internal releases, refactors, infrastructure, monitoring, tests and CI.
-   Dependency bumps with no visible effect.
-   Security hardening. **Never describe an unpatched vulnerability**, and describe a patched one in no more detail than "we fixed a security issue in X".
-   Work on internal tools, admin pages, or anything only Codacy staff see.

List what you dropped in the handoff, one line each with the reason, so a reviewer can bring something back.

## 3. Choose the features and the screenshots

**Each project completed in the window is a feature.** Order them by how much new value they give users, most first. If more than four completed, the smaller ones become Improvements bullets.

**The title names the one or two main features**, as a short phrase, not a sentence about one change:

```markdown
# <Main feature> and <second feature> – <Month D, YYYY>
```

For example "Smarter AI Reviewer and app scanning behind a login". Not "Cloud December 2026", and not a codename. If no project completed in the window, there are no features: use "Codacy Cloud updates – <Month D, YYYY>", skip the feature sections, and say so in the handoff.

**Each feature gets a screenshot** of the change in the product, as users see it. Try these in order:

1.  **The product, on `codacy-acme`.** `codacy-acme` is the public organization Codacy uses for testing, so it holds no customer data. Open the screen there and capture it. Use Claude in Chrome when the person you're working with is signed in to Codacy in their Chrome; otherwise use the built-in browser and ask them to sign in. If `codacy-acme` can't show the change (it needs SSO, a paid plan, or a setting it doesn't have), say so and use the next option.
2.  **Images on the Linear issue or its PR**, in the description, comments or attachments. Use `extract_images` to look at them, and use one only if it shows the shipped UI, not a mockup.
3.  **The Figma delivery file**, only if you can confirm it matches what shipped.

Rules for the image:

-   **No customer data.** No organization, repository, user or file names except those in `codacy-acme` or another Codacy test organization. Crop or blur anything else.
-   Save it as `docs/release-notes/images/<YYYY-MM-DD>-<slug>.png`, lowercase and hyphenated. Crop to the part that changed, at a width that's readable on the page.
-   Write alt text that says what the image shows, not "screenshot".

If you can't get a usable image, leave `<!-- TODO: screenshot of <what, and where in the product> -->` in its place and say so in the handoff. No screenshot is better than a mockup presented as the product.

## 4. Write the page

Start from [`.claude/templates/release-note-roundup.md`](../../templates/release-note-roundup.md) for a roundup, or [`.claude/templates/release-note.md`](../../templates/release-note.md) for anything else. Then read the most recent note of the same kind: it shows the current conventions more reliably than any description here.

**Voice.** This is the one page type that is first person, cheerful, and allowed an exclamation mark: "We've upgraded how ShellCheck works on Codacy! While you previously had to configure ShellCheck analysis directly through the Codacy UI, you can now manage your settings using a configuration file." Don't flatten it into the neutral instructional voice, and don't carry this voice into any other page type. Both are regressions.

**Every item earns its place by saying what's better for the user.**

-   **Lead with the benefit, then the detail.** "**Faster analysis of large pull requests:** Pull requests with thousands of changed files now finish analyzing." Not "Refactored the diff loader."
-   **Say what to do, if anything.** If users must act (enable a pattern, update a CLI, change a setting), say how, or link the page that does.
-   **Link the docs page** for anything that has one, with a relative link.
-   **No ticket numbers, PR numbers, codenames or team names.** Readers don't have them.
-   **Customers by company name only, if at all.** Never a person's name, never one account's usage numbers.

**Structure: read in a minute, scanned in ten seconds.** The page has, in this order:

1.  **The title and a one- or two-sentence intro** (about 35 words) that says what's new in this release, naming the features.
2.  **One section per feature**, under a heading that names it. Each is 40 to 80 words with no bullets: the first sentence says what you can now do, then a concrete example or how to start, then a docs link ("Learn more in [Ignoring files](...)."). Then its screenshot.
3.  **Improvements**: one bullet each, for things that work better than before.
4.  **Fixes**: one bullet each, for things that were broken and now work.
5.  **Tool versions.**

Improvements and Fixes are optional, like every section but the title. An empty heading or "No changes" is noise.

**Improvements and Fixes bullets** start with the product area in bold, then one sentence, about 10 to 25 words:

```markdown
-   **Jira integration:** Retries during short Atlassian outages, instead of disconnecting.
-   **Opengrep:** Large files no longer time out.
```

-   **Areas are what users see in the product or install**: AI Reviewer, Analysis CLI, App scanning, Cloud CLI, Code patterns, Codacy Skills, Integrations, Security and risk management, VS Code extension, or the analyzer's name (ESLint, Opengrep). Sort the bullets by area, alphabetically, so readers find their tool.
-   **One bullet per thing users get, not per release or per ticket.** Merge fixes to the same area into one bullet.
-   **No nested lists**, anywhere on the page.

**CLIs, IDE extensions and Codacy Skills** go in **Improvements** or **Fixes**, under their own area, held to the same bar as the product: what users can now do from the terminal, the editor or their agent. Merge the releases in the window into one bullet per capability, and end it with the version to update to ("Update to Codacy Analysis CLI 0.36.0."). A release that only changed internals gets no bullet. A completed project that ships in a CLI or a skill is a feature like any other.

**Tool versions.** List the updated tools in full, as "**<Tool>** has a new version: <new> (updated from <old>)". Put the unchanged tools in a collapsed block, so they don't take over the page:

```markdown
??? note "Unchanged tools (<count>)"

    -   **<Tool>**: <version>
```

This is the one place a release note hides content: the list is reference, not news, and [`formatting.md`](../../reference/formatting.md) otherwise keeps collapsibles for alternatives. Set `Codacy_tools_version_old` to the previous roundup's `Codacy_tools_version_new`, and `Codacy_tools_version_new` to the last tag on or before the window's end. An image bump isn't a tool version: most image changes keep the same tool.

To get the real versions:

1.  Read `docker-list.txt` in `codacy/codacy-tools` at both tags, and list the images whose tag changed.
2.  For each changed image, read the underlying tool version in the image's own repository at the new image tag (`package.json`, `requirements.txt`, `Dockerfile`, `build.sbt` and similar), and compare it with the version in the previous roundup.
3.  Only tools whose version changed go in the Updated list. Codacy's own tools, such as Scalameta Pro and `ai-detect`, have no upstream version: leave them out of both lists.
4.  Check that the new tag reached production before the window ended (the codacy-tools production deploy). A tag waiting for approval belongs to the next roundup.

The Codacy team's `tool-version-diff` skill automates steps 1 to 3 with a script. Use it if you have it.

**What Vale flags in release notes.** It flags first person and the exclamation mark; leave those. Put error messages and exit codes in backticks (`exited with code 137`), or Vale reports punctuation inside quotes. Write "get stuck" rather than "hang", which the inclusive-language check flags.

**Self-hosted notes** link to pages with relative links, never to `docs.codacy.com/vX.Y/`: those versions are being retired.

The formatting rules in [`.claude/reference/formatting.md`](../../reference/formatting.md) still apply. A release note is short, not exempt.

## 5. Register it: three edits

1.  **The page**, named as above.

2.  **A bullet in `docs/release-notes/index.md`.** Under the correct channel section and the correct `### <year> {.release-series}` heading, newest first. The link text is the page title.

    ```markdown
    -   [<Page title>](cloud/cloud-YYYY-MM-DD.md)
    ```

3.  **A `nav:` entry in `mkdocs.yml`**, under `Release notes` → the channel → the year, also newest first.

**Edit 2 is the one that gets skipped.** Nothing catches it: the page is in `nav:`, so the build passes, and the note is missing from the index. That index matters more here than elsewhere because release notes are excluded from the site search index (check `exclude-search` in `mkdocs.yml`), so the index link and the RSS feed are how readers find them.

If the year heading doesn't exist yet, add it in the same form as the existing ones, in both the index and the nav. The first roundup of each year needs this.

## 6. Verify

```bash
mkdocs build --strict
vale docs/release-notes/cloud/<file>.md
```

-   Confirm all three edits by eye, and name each one in the handoff.
-   Confirm both lists are newest first, and that the note is under the right year in both.
-   Confirm the link in `index.md` resolves to the new file, and that the screenshot renders.
-   Read every item once more against its go-live date and the window.
-   Vale flags the `github.com/codacy` URLs in the front matter on every note with tool versions, and the spaced en dash in the title, which is the convention for release-note titles. Leave those. In CI, Vale only comments on added lines and never fails the build, so read its comments on the PR.

## Unattended run

The roundup can run with no one watching, for example as a scheduled cloud task every other Monday. Then the run's only output is a draft pull request, and everything a person must still do is a checklist in it.

### What the run needs

| Access | For |
|---|---|
| Linear connector, read only | Issues, projects, state history |
| GitHub token that reads Codacy's private repositories | Go-live evidence: merged PRs, release tags, where feature flags are checked |
| GitHub write access to `codacy/docs` | Pushing a branch and opening the draft pull request |
| npm and the public Codacy API, no auth | CLI releases and tool versions |
| `mkdocs` (from `requirements.txt`) and Vale installed | Section 6 |
| Slack connector, read only (optional) | A second source for go-live dates |

**If a source can't be reached, carry on.** Leave out what depends on it, say which source failed and what it would have checked in the pull request, and finish the rest. Don't stop, and don't fill the gap from memory.

### What the run never does

-   **Sign in anywhere.** It holds no Codacy, Linear or Slack credentials beyond the connectors and the token it was given.
-   **Decide what it can't verify.** A go-live date it can't confirm, a feature flag it can't see in production, a close call on which feature leads: each becomes a checklist item, not a guess.
-   **Publish.** It opens a draft, never merges, and posts nowhere unless the person who set up the schedule asked it to.

### The draft pull request

Name the branch `release-notes/cloud-YYYY-MM-DD` and title the pull request "Release notes: Cloud, <window>". The page goes in with `TODO` markers where a person must act. The pull request description holds the handoff below, plus a checklist of what's left for a person, one box per item:

```markdown
## Before merging

- [ ] Screenshot of <feature>: <the screen in codacy-acme, and what to show>. Save it as `docs/release-notes/images/<YYYY-MM-DD>-<slug>.png`.
- [ ] Confirm <change> is on in production: it's behind <flag>.
- [ ] Confirm go-live date of <change>: <what's unclear>.
- [ ] Order of features: the run put <A> first because <reason>.
- [ ] Close <project> in Linear: all its issues are Done. Its items are held back until then.
- [ ] Review and merge.
```

Leave out a box that doesn't apply. There.s a screenshot box for every feature: an unattended run can't capture one.

## Handoff

-   The window, the three files you edited, and the image.
-   For every item, its Linear issue IDs (or release), its source and its go-live date, in a table. The page has no ticket numbers, so this is how reviewers trace each bullet. They check dates more than prose.
-   What you dropped and why, what you pulled in from an earlier window, and what you left for the next one.
-   Every `TODO` marker, which checks ran, and which you couldn't run.

Nothing is committed or pushed unless you were asked to. An unattended run counts as asked: it pushes its branch and opens the draft pull request, and nothing else.
