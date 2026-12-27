# renovate-config

Shared [Renovate](https://docs.renovatebot.com/) preset for the compose stacks and apps Arcane deploys.

Each stack repo extends it from its own `renovate.json`:

```json
{ "extends": ["github>tkightly/renovate-config"] }
```

- Minor and patch bumps have a weekly window, London time: branches are created only before 06:00 on Saturday (`schedule`), and Renovate merges their PRs once CI checks pass, any time on Saturday or Sunday (`automergeSchedule`; each merge redeploys its stack). A bump whose checks fail stays open and is assigned for review.
- Majors are raised as soon as they're released (`schedule: ["at any time"]`) and never auto-merge.
- Renovate merges its own PRs (`platformAutomerge: false`) instead of turning on GitHub's auto-merge. GitHub's waits only for required checks, and path-filtered workflows can't be required, so it needed a `gate` job that held a hosted runner while the real checks queued. Renovate looks at every check on the branch, required or not, and doesn't merge if any is pending or failed, or if none ran. So repos need no `gate.yml` and no required check, and "Allow auto-merge" can be off. It merges on a later run than the one that raised the PR, and only one or two PRs a run, so a repo's PRs merge one after another over the weekend. Your own PRs aren't held back by anything: check them before merging.
- Repos that only hold configuration also extend `:config-repo` (below), which merges without waiting for checks.
- Minor and patch bumps wait 3 days after release before Renovate raises them (`minimumReleaseAge`), so a bad release is usually pulled or patched first. There's no wait for our own `tkightly/**` releases, or for images on GHCR and other non-Docker-Hub registries: those return no release timestamp, and Renovate would hold them forever. Majors aren't delayed. Held updates show as pending on the Dependency Dashboard.
- Every minor and patch PR, whichever manager, gets an `automerge` label, so PRs that will merge themselves stand out from ones waiting on review.
- PRs that need review are assigned to @tkightly, who is also requested as a reviewer; auto-merged ones aren't (`assignAutomerge` defaults to false and covers both).
- Every PR body mentions @tkightly (`prBodyNotes`), so all Renovate PRs across repos, auto-merging ones included, show up under [Mentioned](https://github.com/pulls/mentioned).
- Dockerfile `FROM` tags, Go modules, npm packages and GitHub Actions are updated too. Actions include `uses:` pins of reusable workflows, such as `tkightly/shared-workflows/...@v1.1.0`.
- Non-major Go, npm and Actions bumps are grouped into one PR per manager and auto-merge in the same weekend window, also once CI checks pass.
- Every repo needs CI that runs on `pull_request`, unless it extends `:config-repo`: with no checks, Renovate never auto-merges and never assigns the PR, so it sits open unnoticed.
- Outside the window, Renovate doesn't create minor and patch branches, but it does process the ones already open (`updateNotScheduled: true`). It has to: with `false` it skips them entirely, merging included, so a PR whose CI finished after 06:00 would wait a week. The cost is that an upstream release can push an open branch again and re-run its CI. Majors aren't covered by the window: they're raised at any time, and their branch is pushed again for every new release in that major until it's merged. Security fixes ignore the schedule, and the Dependency Dashboard can create a pending update straight away.
- Branches are only rebased when they conflict (`rebaseWhen: conflicted`). With automerge on, the default rebases every open branch whenever main moves, re-running all its CI each time. The checks in `tkightly/shared-workflows` don't re-run on main after a merge (to save Actions minutes), so two PRs that pass on their own but clash once both are merged are caught by the next PR or scheduled run, not by main's push.
- Repos with path-filtered workflows need every file Renovate touches (package and module files, Dockerfiles, Compose files, workflows) to trigger at least one of them, so no Renovate PR is left without checks.
- `@playwright/test` gets a `Playwright` PR of its own, which also bumps the `mcr.microsoft.com/playwright:vX.Y.Z-...` image pinned in workflows (a regex custom manager): the image only has its own version's browsers, so the two have to move together.
- Our own `ghcr.io/tkightly/*` images are updated too, labelled `own-image`. Their releases come from release-please (semver tags such as `1.0.0`), so stacks pin a version and get a PR when a new one is published. All of a stack's own images are bumped in one `own images` PR, so an app's backend and frontend, released together, are deployed in step; minor and patch bumps auto-merge like any other image, and a major gets its own `own images` PR for review. The images are private, so Renovate reads them with `GHCR_READ_TOKEN`: a classic GitHub token with only `read:packages`, stored as a secret in the Mend developer portal (never in a repo). Without it, Renovate can't see their tags.
- Kubernetes manifests are updated too: `image:` lines in any YAML under `deploy/` (the `kubernetes` manager, which has no default file patterns), `images:` entries in `kustomization.yaml` (`kustomize`), and Helm charts in Argo CD Applications (`argocd`, which also has no default file patterns, so a GitOps repo sets its own, along with any extra `kubernetes` paths). Our own `ghcr.io/tkightly/*` images are skipped in those managers: an app's release workflow points its overlay at the new tag through `deploy-tag.yml` in `tkightly/shared-workflows`, so Renovate would only race it.
- Commit messages and PR titles always use Conventional Commits (`:semanticCommits`). Without it, Renovate only does so in repos whose recent history already does. Production npm and Go dependencies and Dockerfile `FROM` images get `fix(deps):`, which makes release-please cut a patch release, so a base image bump publishes a new image; everything else (Compose images, Actions, dev dependencies) gets `chore(deps):`, which doesn't.
- No hourly cap on new PRs (`config:recommended` allows 2 an hour, which left updates queued as "Rate-Limited" on the Dependency Dashboard); the default limit of 10 open PRs still applies.

## Config-only repos

Repos with only manifests or charts, and nothing to build or test, extend a second preset after the default:

```json
{ "extends": ["github>tkightly/renovate-config", "github>tkightly/renovate-config:config-repo"] }
```

All minor and patch bumps come as one PR, and Renovate merges it without waiting for checks (`ignoreTests`), normally in the run that raises it. Their check workflows skip PRs opened by `renovate[bot]` and still run on everyone else's. Majors wait for review. Don't use it where merging applies changes that need a plan read first, such as `cloudflare-infra`.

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
