---
name: docs-release-note
description: Write a Codacy release note for something that has shipped. Covers the two-week Cloud roundup ("write the release note", "what shipped since the last release note", "draft this fortnight's release notes"), a single-topic note ("announce that X shipped"), and Self-hosted releases. Release notes have their own filename convention and their own voice, and they need two edits rather than one: the page and its `nav:` entry. The roundup also needs a sweep of Linear, the CLIs, the IDE extensions, the skills and the analyzer tools, with every item's go-live date checked against the window. It can run unattended, for example as a scheduled cloud task, and then ends in a draft pull request with a checklist of what a person must still do, including the main feature's screenshot.
---

# Writing a release note

Three things make release notes different from every other page in the repo:

-   **The filename is date-based**, not title-based.
-   **The voice is a deliberate exception** to the house style.
-   **Registering the note takes two edits**: the page and its `nav:` entry. The release notes homepage and its Cloud and Self-hosted feeds list notes on their own, from the filename, so don't edit `docs/release-notes/index.md`.

There are three kinds of note. Pick one first:

| Kind | When | Filename |
|---|---|---|
| **Cloud roundup** | Every two weeks: everything that shipped to Codacy Cloud since the last roundup | `docs/release-notes/cloud/cloud-YYYY-MM-DD.md`, dated the last day of the window |
| **Single-topic Cloud note** | One change that needs its own page: a breaking change, a migration, a new tool, something users must act on | `docs/release-notes/cloud/cloud-YYYY-MM-<slug>.md` |
| **Self-hosted release** | A new Self-hosted version | `docs/release-notes/self-hosted/self-hosted-vX.Y.Z.md`. Start from `docs-self-hosted-version`, which hands back here for the note |

Until November 2026, roundups were monthly and named `cloud-YYYY-MM.md`.

Sections 1 to 3 are for the roundup. A single-topic or Self-hosted note skips to [section 4](#4-write-the-page) and uses [`.claude/templates/release-note.md`](../../templates/release-note.md).

## 1. Set the window

The roundup covers **the day after the previous roundup's window ended, up to and including the day you run it.**

-   **Find and read the previous roundup.** It's the cloud release note. Its filename date is the last day it covered. You need it to avoid repeating items, to pick up items it missed, and to take its last analyzer tools tag as your starting point.
-   **State the window in the first line of your handoff**, for example "1–13 December 2026". Every inclusion decision below is made against it.

## 2. Collect what shipped

Go through every source below. For each candidate, write down the go-live date and its evidence before deciding anything. Most mistakes in past roundups were items that merged in one window and reached users in another.

### Where to look

| Area | Source | How |
|---|---|---|
| Codacy Cloud features | Linear projects in the Odin, TCE and Tarot teams that **finished** in the window: see [Projects decide what's in](#projects-decide-whats-in). Project milestones don't count | `list_projects`, then the project's issues |
| Codacy Cloud fixes and improvements | Linear issues with no project, **completed** in the window in the Odin (OD), TCE and Tarot (TAR) teams, bugs included. Tarot owns most analyzer tool fixes | `list_issues` with `completedAt`, then `get_issue` with `stateHistory` and `attachments` |
| Codacy Analysis CLI | npm `@codacy/analysis-cli` and the `codacy/analysis-cli` releases | `npm view @codacy/analysis-cli time --json` |
| Codacy Cloud CLI | npm `@codacy/codacy-cloud-cli` and the `codacy/codacy-cloud-cli` releases | `npm view @codacy/codacy-cloud-cli time --json` |
| IDE extensions | `codacy/codacy-vscode-extension` and `codacy/codacy-intellij-extension` releases and changelogs | `gh release list -R <repo>` |
| Codacy MCP server | `codacy/codacy-mcp-server` releases | `gh release list -R <repo>` |
| Codacy Skills | `codacy/codacy-skills`: new skills and user-visible changes to existing ones | `gh api "repos/codacy/codacy-skills/commits?since=<start>"` |
| Analyzer tools | `codacy/codacy-tools` release tags, from the previous roundup's `Codacy_tools_version_new` to the last release tag in production by the window's end | `docker-list.txt` at each tag, then the real tool version in each changed image's repository. See **Tool versions** in section 4 |

Some service repositories are private, and the GitHub token may not read them. Then use the Linear state history and the PR attachments on the issue as evidence, and say so in the handoff.

### Projects decide what's in

**A new capability that belongs to a Linear project goes in only once that project is finished.** A project is finished when it's set to **Completed**, or when **all its issues are Done**. Until then, leave its new capabilities out, even if an issue is Done and live: the feature may still grow or move. When the project finishes, include all its user-facing work, including issues that went live in earlier windows.

**Fixes don't wait for their project.** Some projects are buckets of bugs, such as "Fix MORE SRM bugs" or a reliability project, and they may never close. An issue labelled **Bug**, or one that makes something that was broken work again, goes in as soon as it's live, whatever project it's in.

Teams don't close projects as soon as the work ships. Odin leaves finished projects in a working status, such as **Dev Sprint (Done)**, and sets them to Completed in batches, sometimes weeks later. So the project status alone leaves most product work out of the roundup.

-   **Check the project of every candidate issue** with `get_issue` (field `project`), then the project with `get_project`, and its issues with `list_issues` filtered by project, in every state.
-   **All its issues are Done** means none is left in Triage, Backlog, Todo, In Progress or any other open state. Canceled and Duplicate issues don't count either way. A project with no issues at all isn't finished.
-   **It finished in the window** if it was set to Completed in the window, or if its last open issue moved to Done in the window, whichever came first.
-   **Finished earlier but not in any note?** Include it, and say so in the handoff.
-   **Already announced?** Until November 2026, the monthly notes announced work issue by issue, so some of a project's work may already be in an earlier note. Read the previous roundups. Only what they don't already say goes in, as an Improvements bullet if the main feature was announced before.
-   **Finished by its issues but not set to Completed?** Include it, and name it in the handoff so someone can close it in Linear.
-   **Milestones don't count.** A finished milestone in an unfinished project is still unfinished.
-   **Decide from the issue list, not the project's name or status.** A project you leave out must have at least one open issue you can name. If you can't name one, the project is finished: include it.
-   **Issues with no project** are judged on their own, by the rules below. These are mostly bugs and support fixes.
-   **Public releases have shipped.** A CLI, extension or MCP server version on npm or a marketplace is in users' hands from its publish date, whatever project its changes belong to. Give each user-visible change in it a bullet under its area.
-   **Tool image releases without a Linear issue:** find the issue behind each change from the PR title, branch or body, and apply the rules above. If there's no issue at all, judge it on its own.
-   **List what you left out for this reason** under "How the run decided" in the handoff, grouped by project, with the issues still open in each, so it's easy to pick up when the project finishes.

### Deciding whether it shipped in the window

-   **It counts from when users could use it**, not from when it merged. In Linear, that's the move to **Done**, whichever came first once the code reached production. A CLI or extension counts from its publish date on npm or the marketplace.
-   **Behind a feature flag that's off for customers?** It hasn't shipped. It goes in the roundup in which the flag is turned on. See "Checking feature flags" below.
-   **Went live after the window ends?** It belongs to the next roundup, even if the Linear issue closed inside the window. Check CLI and extension release dates especially: they're easy to pull forward by mistake.
-   **Went live in an earlier window but isn't in any note?** Include it, and say so in the handoff. Check the previous roundup first, so it isn't there twice.
-   **Not sure?** Look for a second source: a Slack announcement, a docs PR, a release tag. If you still can't tell, keep the item with `<!-- TODO: verify go-live date -->` and list it in the handoff. Don't guess.

### Checking feature flags

Check every feature and improvement for a flag before you include it. A Done issue and a merged pull request don't mean customers have it.

**Web app flags live in LaunchDarkly** (project `default`, environment `production`). They're the only flags there: no backend service uses LaunchDarkly.

1.  **Find the flag in the code.** Search `codacy-spa` for the component the change touched, or for `flags.` near it. Flag keys are camelCase in the code (`tempIgnoreRules`) and kebab-case in LaunchDarkly (`temp-ignore-rules`).
2.  **Read the whole flag in production**, not the flag list. The list's `on: true` only means targeting is enabled. What customers get is the default rule (the fallthrough) plus any enabled rules. A flag that serves `true` only to named Codacy staff or to Codacy's own organizations is off for customers.
3.  **Off for customers:** leave the change out, and give one line under "How the run decided" with the flag key and what it serves.
4.  **On for everyone:** it counts from when the default rule changed to `true`, not from the issue's Done date. Read the change history if the dates differ.

**Backend flags aren't in LaunchDarkly.** A service gates new work with a config value, an organization allowlist or a plan check, and you can't read those. Use Linear instead: look for an open issue to turn it on, enable it or roll it out, in the feature's project and in any project its work depends on. For example, "Check the stack setup on dev and turn it on in production".

-   **An open rollout issue:** leave the change out, and say in the handoff: "Include <change> once <issue> is Done."
-   **A flag named in the issue or pull request but no rollout issue:** include the change, and add the "Confirm <change> is on in production" box.

**No LaunchDarkly access?** Treat web app flags like backend ones, and say in the handoff that LaunchDarkly couldn't be read.

**Never make a change you're unsure of a main feature.** The title and the image stay with that version of the page.

### Keeping only what users notice

**When in doubt, include it.** The roundup is the record of what changed, and readers scan it for their tool or their bug. The September to November 2026 notes left little out: small fixes such as a reset-filters link that works again, or a table that now loads past 100 rows, each got a bullet. A fix first reported by one customer still goes in if anyone using that feature could have hit it. Describe the fix, never the customer.

Every item must say what a Codacy user sees, can now do, or no longer runs into. Drop only:

-   Internal releases, refactors, infrastructure, monitoring, tests and CI.
-   Dependency bumps with no visible effect.
-   Security hardening. **Never describe an unpatched vulnerability**, and describe a patched one in no more detail than "we fixed a security issue in X".
-   Work on internal tools, admin pages, or anything only Codacy staff see.

Anything else you leave out, and anything you're unsure about, goes under "How the run decided" in the handoff, so the reviewer makes the call, not the run.

## 3. Choose the features and the screenshot

**Each project that finished in the window is a feature.** Order them by how much new value they give users, most first. If more than four finished, the smaller ones become Improvements bullets.

**The title names the one or two main features**, as a short phrase, not a sentence about one change:

```markdown
# <Main feature> and <second feature> – <Month D, YYYY>
```

For example "Smarter AI Reviewer and app scanning behind a login". Not "Cloud December 2026", and not a codename. If no project finished in the window, there are no features: use "Codacy Cloud updates – <Month D, YYYY>", skip the feature sections, and say so in the handoff.

**The main feature gets an image** of the change in the product, as users see it. Make it with [`screenshot.md`](screenshot.md): the product UI rebuilt from production, on a light frame, with no headline. That needs Claude in Chrome, so a scheduled run can't make it: leave a TODO marker that names the screen to capture right above the main feature's heading, as Linear's changelog does, and add the screenshot box to the pull request checklist.

## 4. Write the page

Start from [`.claude/templates/release-note-roundup.md`](../../templates/release-note-roundup.md) for a roundup, or [`.claude/templates/release-note.md`](../../templates/release-note.md) for anything else. Then read the most recent note of the same kind: it shows the current conventions more reliably than any description here.

**Voice.** This is the one page type that is first person, cheerful, and allowed an exclamation mark: "We've upgraded how ShellCheck works on Codacy! While you previously had to configure ShellCheck analysis directly through the Codacy UI, you can now manage your settings using a configuration file." Don't flatten it into the neutral instructional voice, and don't carry this voice into any other page type. Both are regressions.

**Every item earns its place by saying what's better for the user.**

-   **Write from the issue's description and its pull request, not its title.** Titles are written for the team and often describe the symptom loosely, or the wrong way round. Say what was wrong and what happens now. If neither makes it clear, list the item under "How the run decided".
-   **Lead with the benefit, then the detail.** "**Faster analysis of large pull requests:** Pull requests with thousands of changed files now finish analyzing." Not "Refactored the diff loader."
-   **Say what to do, if anything.** If users must act (enable a pattern, update a CLI, change a setting), say how, or link the page that does.
-   **Link the docs page** for anything that has one, with a relative link.
-   **No ticket numbers, PR numbers, codenames or team names.** Readers don't have them.
-   **Customers by company name only, if at all.** Never a person's name, never one account's usage numbers.

**Structure: read in a minute, scanned in ten seconds.** The page has, in this order:

1.  **The title and a one- or two-sentence intro** (about 35 words) that says what's new in this release, naming the features.
2.  **The screenshot of the main feature**, straight after the intro and above that feature's heading.
3.  **One section per feature**, under a heading that names it. Each is 40 to 80 words with no bullets: the first sentence says what you can now do, then a concrete example or how to start, then a docs link ("Learn more in [Ignoring files](...).").
4.  **Improvements**: one bullet each, for things that work better than before.
5.  **Fixes**: one bullet each, for things that were broken and now work.
6.  **Tool versions.**

Improvements and Fixes are optional, like every section but the title. An empty heading or "No changes" is noise.

**Improvements and Fixes bullets** start with the product area in bold, then one sentence, about 10 to 25 words:

```markdown
-   **Jira integration:** Retries during short Atlassian outages, instead of disconnecting.
-   **Opengrep:** Large files no longer time out.
```

-   **Areas are what users see in the product or install**: AI Reviewer, Analysis CLI, App scanning, Cloud CLI, Code patterns, Codacy Skills, Integrations, Security and risk management, VS Code extension, or the analyzer's name (ESLint, Opengrep). Sort the bullets by area, alphabetically, so readers find their tool.
-   **One bullet per thing users get, not per release or per ticket.** Merge fixes to the same area into one bullet.
-   **No nested lists**, anywhere on the page.

**CLIs, IDE extensions and Codacy Skills** go in **Improvements** or **Fixes** under their own area, held to the same bar: what users can now do from the terminal, editor or agent. One bullet per capability across the window's releases, ending with the version to update to ("Update to Codacy Analysis CLI 0.36.0."). Internals-only releases get no bullet. A finished project that ships in a CLI or skill is a feature.

**Tool versions.** List the updated tools in full, as "**<Tool>** has a new version: <new> (updated from <old>)". Put the unchanged tools in a collapsed block, so they don't take over the page:

```markdown
??? neutral "Unchanged tools (<count>)"

    -   **<Tool>**: <version>
```

The collapsible is the one exception to [`formatting.md`](../../reference/formatting.md): the list is reference, not news. An image bump isn't a tool version: most keep the same tool.

**The two tag fields in the front matter** chain the roundups together: each note's `Codacy_tools_version_new` is the next note's `Codacy_tools_version_old`, and the tool versions are the difference between them.

-   **Only release tags count.** A release tag is a plain version number cut from `master`, such as `9.12.8`. A tag with a suffix, such as `9.11.24-improveopengrep.1.sha.cce50f7d`, is a build from a feature branch, not a release. Never use one in either field.
-   **`Codacy_tools_version_old`** is the previous roundup's `Codacy_tools_version_new`. If that's a branch build, use the last release tag on or before the previous roundup's last day instead, and say so in the handoff.
-   **`Codacy_tools_version_new`** is the last release tag that reached production by the window's end. If you can't confirm when a tag reached production, use the last release tag cut before the window's last day, not one cut on the day you run, and add a box to the pull request checklist to confirm it.

To get the real versions:

1.  Read `docker-list.txt` in `codacy/codacy-tools` at both tags, and list the images whose tag changed.
2.  For each changed image, read the tool version in its repository at the new tag (`package.json`, `requirements.txt`, `Dockerfile`, `build.sbt`), and compare it with the previous roundup.
3.  Only tools whose version changed go in the Updated list. Codacy's own tools, such as Scalameta Pro and `ai-detect`, have no upstream version: leave them out of both lists.
4.  Check the new tag reached production before the window ended. A tag waiting for approval goes in the next roundup.

The Codacy team's `tool-version-diff` skill automates steps 1 to 3 with a script. Use it if you have it.

**What Vale flags in release notes.** It flags first person and the exclamation mark; leave those. Put error messages and exit codes in backticks (`exited with code 137`), or Vale reports punctuation inside quotes. Write "get stuck" rather than "hang", which the inclusive-language check flags.

**Self-hosted notes** link to pages with relative links, never to `docs.codacy.com/vX.Y/`: those versions are being retired.

The formatting rules in [`.claude/reference/formatting.md`](../../reference/formatting.md) still apply. A release note is short, not exempt.

## 5. Register it: two edits

1.  **The page**, named as above.
2.  **A `nav:` entry in `mkdocs.yml`**, under `Release notes` → the channel → the year, newest first.

If the year heading doesn't exist yet in the nav, add it in the same form as the existing ones. The first roundup of each year needs this.

The feeds on `docs/release-notes/index.md`, `release-notes/cloud/` and `release-notes/self-hosted/` are built from the note files by `theme/hooks/release_notes.py`, so don't edit `index.md`. What the hook reads:

-   **The filename** sets the kind and the date: `cloud-YYYY-MM-DD.md` is a release, `cloud-YYYY-MM-<slug>.md` an announcement, and a Self-hosted note's date comes from its "released on <Month D, YYYY>" line.
-   **The title** is the entry's heading. Its ` – <date>` ending is dropped on the feeds and the note, because the date column shows it.
-   **The intro and its image** are what a release's entry shows, with a link that counts its updates: one per feature section, plus each item in Improvements and Fixes. So the intro names the main features.

## 6. Verify

```bash
mkdocs build --strict
vale docs/release-notes/cloud/<file>.md
```

-   Confirm both edits by eye, and name each one in the handoff.
-   Confirm the `nav:` entry is newest first and under the right year.
-   Confirm the note is the first entry on `release-notes/` and `release-notes/cloud/` in the built site, and that the screenshot renders on the note and in its feed entry.
-   Read every item once more against its go-live date and the window.
-   Vale flags the `github.com/codacy` URLs in the front matter on every note with tool versions, and the spaced en dash in the title, which is the convention for release-note titles. Leave those. In CI, Vale only comments on added lines and never fails the build, so read its comments on the PR.

## Unattended run

The roundup can run with no one watching, for example as a scheduled cloud task every other Monday. Then the run's output is a draft pull request, with a checklist of what a person must still do on the page, and a private handoff in its final reply.

### What the run needs

| Access | For |
|---|---|
| Linear connector, read only | Issues, projects, state history |
| GitHub token that reads Codacy's private repositories | Go-live evidence: merged PRs, release tags, where feature flags are checked |
| LaunchDarkly connector, read only | Whether a web app flag is on for customers. Without it, the checklist asks a person to confirm |
| GitHub write access to `codacy/docs` | Pushing a branch and opening the draft pull request |
| npm and the public Codacy API, no auth | CLI releases and tool versions |
| `mkdocs` (from `requirements.txt`) and Vale installed | Section 6 |

**If a source can't be reached, carry on.** Leave out what depends on it, say in the handoff which source failed and what it would have checked, and finish the rest. Don't stop, and don't fill the gap from memory.

### The draft pull request

Name the branch `release-notes/cloud-YYYY-MM-DD` and title the pull request "Release notes: Cloud, <window>". The page goes in with `TODO` markers where a person must act.

**`codacy/docs` is public.** Anyone can read the pull request's title, branch, description, commits and comments, and they stay readable after it's closed. So the description holds only what the page itself makes public, and the handoff goes to a private place (see [Handoff](#handoff)). Never put any of these in the pull request:

-   Work that hasn't shipped or that you held back: its project, issue titles or issue IDs.
-   Feature flag keys and who they serve.
-   Internal project names, codenames, team processes, services and private repositories.
-   Customers, people's names and email addresses, and links to Linear, Slack or LaunchDarkly.

Keep the description under 25 lines:

```markdown
**Window:** <window>. Edits: the note and `mkdocs.yml`.

## Before merging

- [ ] Required: image of <main feature>, replacing its TODO marker. Ask Claude Code to make it with `.claude/skills/docs-release-note/screenshot.md`: it rebuilds the screen from codacy-acme, Codacy's test organization, so it shows no customer data. Save it as `docs/release-notes/images/<YYYY-MM-DD>-<slug>.png`, with alt text that says what it shows.
- [ ] Confirm <change> is on for customers in production.
- [ ] Confirm go-live date of <change>: <what's unclear>.
- [ ] Confirm `Codacy_tools_version_new` (<tag>) reached production by <window's last day>.
- [ ] Review and merge.

## Sources

| Section | Issues or release |
|---|---|
| <feature heading> | OD-1247, OD-1248 |
| Cloud CLI | 1.18.0 |

Checks: <checks that ran>. Not run: <checks that couldn't run>.
```

Leave out a box that doesn't apply. The screenshot box is always there, marked required. Issue IDs go in the Sources table only for items on the page.

## Handoff

The handoff is private. In an unattended run it's the run's final reply, which only the task's owner can read. In a local run it's your reply in the chat. Never write it to the repository, a commit, the pull request or a comment on it. Keep it to one line per item:

-   The window, and the pull request link.
-   The go-live date of each item on the page, with its source. Reviewers check dates more than prose.
-   **How the run decided**: every judgement call, one line each with its reason, so the reviewer can overturn it. That covers what you held back for an unfinished project or a feature flag (with the open issues or the flag), what you pulled in from an earlier window, what you left for the next one, what you merged into one bullet, the order of the features, and each item you weren't sure was user-visible. Group the internal items you dropped (refactors, infrastructure, dependency bumps) into one line per kind, not one per ticket.
-   **In Linear**: projects to close because all their issues are Done, and changes to include once their rollout issue is Done.
-   Every `TODO` marker, which sources and checks failed, and what they would have checked.

Nothing is committed or pushed unless you were asked to. An unattended run counts as asked: it pushes its branch and opens the draft pull request, and nothing else.
