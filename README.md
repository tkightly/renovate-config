# renovate-config

Shared [Renovate](https://docs.renovatebot.com/) preset for the compose stacks and apps Arcane deploys.

Each stack repo extends it from its own `renovate.json`:

```json
{ "extends": ["github>tkightly/renovate-config"] }
```

- Minor and patch image bumps auto-merge once CI checks pass, only between 22:00 Friday and 08:00 Saturday London time (each merge redeploys its stack); majors open a PR. A bump whose checks fail stays open and is assigned for review.
- Every minor and patch PR, whichever manager, gets an `automerge` label, so PRs that will merge themselves stand out from ones waiting on review.
- PRs that need review are assigned to @tkightly, who is also requested as a reviewer; auto-merged ones aren't (`assignAutomerge` defaults to false and covers both).
- Every PR body mentions @tkightly (`prBodyNotes`), so all Renovate PRs across repos, auto-merging ones included, show up under [Mentioned](https://github.com/pulls/mentioned).
- Dockerfile `FROM` tags, Go modules, npm packages and GitHub Actions are updated too. Actions include `uses:` pins of reusable workflows, such as `tkightly/shared-workflows/...@v1.1.0`.
- Non-major Go, npm and Actions bumps are grouped into one PR per manager and auto-merge between 22:00 Saturday and 08:00 Sunday, also once CI checks pass.
- Every stack repo needs CI that runs on `pull_request`: with no checks, Renovate never auto-merges and never assigns the PR, so it sits open unnoticed.
- Renovate only creates and updates branches between 18:00 Friday and 08:00 Sunday (`schedule`, with `updateNotScheduled: false`), just ahead of the auto-merge windows. Each PR's CI then runs about once a week instead of after every upstream release. Security fixes ignore the schedule, and the Dependency Dashboard can create a pending update straight away.
- Branches are only rebased when they conflict (`rebaseWhen: conflicted`). With automerge on, the default rebases every open branch whenever main moves, re-running all its CI each time; main's own CI still tests the merged result.
- Repos with path-filtered workflows need every file Renovate touches (package and module files, Dockerfiles, Compose files, workflows) to trigger at least one of them, so no Renovate PR is left without checks.
- `@playwright/test` gets a `Playwright` PR of its own, which also bumps the `mcr.microsoft.com/playwright:vX.Y.Z-...` image pinned in workflows (a regex custom manager): the image only has its own version's browsers, so the two have to move together.
- Our own `ghcr.io/tkightly/*` images are updated too, labelled `own-image`. Their releases come from release-please (semver tags such as `1.0.0`), so stacks pin a version and get a PR when a new one is published; minor and patch bumps auto-merge like any other image. The images are private, so Renovate reads them with `GHCR_READ_TOKEN`: a classic GitHub token with only `read:packages`, stored as a secret in the Mend developer portal (never in a repo). Without it, Renovate can't see their tags.
- No hourly cap on new PRs (`config:recommended` allows 2 an hour, which left updates queued as "Rate-Limited" on the Dependency Dashboard); the default limit of 10 open PRs still applies.

`:dockerfile` and `:ci` are now deprecated no-ops kept for compatibility; drop them from `extends`.

The Mend Renovate app must be installed on this repo as well as the stack repos, or private repos can't read the preset. The same goes for `tkightly/shared-workflows`, or Renovate can't see its release tags.

## PR digest

`.github/workflows/pr-digest.yml` posts every open PR across @tkightly's (non-archived) repos to Discord daily at 08:00 UTC, grouped into Renovate and other PRs, with each PR's CI state. It can also be run by hand from the Actions tab.

It needs two repo secrets:

| Secret | Value |
|---|---|
| `PR_DIGEST_TOKEN` | Fine-grained PAT for all repos, read-only: Pull requests, Contents, Commit statuses, Checks (Metadata is added automatically) |
| `PR_DIGEST_DISCORD_WEBHOOK` | Discord channel webhook URL |

Preview locally with `OWNER=tkightly python3 scripts/pr-digest.py --dry-run`.
