# renovate-config

Shared [Renovate](https://docs.renovatebot.com/) preset for the compose stacks and apps Arcane deploys.

Each stack repo extends it from its own `renovate.json`:

```json
{ "extends": ["github>tkightly/renovate-config"] }
```

- Minor and patch image bumps auto-merge, only between 22:00 Friday and 08:00 Saturday London time (each merge redeploys its stack); majors open a PR.
- PRs that need review are assigned to @tkightly, who is also requested as a reviewer; auto-merged ones aren't (`assignAutomerge` defaults to false and covers both).
- Dockerfile `FROM` tags, Go modules, npm packages and GitHub Actions are updated too. Actions include `uses:` pins of reusable workflows, such as `tkightly/shared-workflows/...@v1.1.0`.
- Non-major Go, npm and Actions bumps are grouped into one PR per manager and auto-merge between 22:00 Saturday and 08:00 Sunday, only once CI checks pass; a repo without CI gets the PR to review instead.
- `registry.internal.taucetifive.com` and `ghcr.io/tkightly` images are skipped (versioned by their own CI).
- No hourly cap on new PRs (`config:recommended` allows 2 an hour, which left updates queued as "Rate-Limited" on the Dependency Dashboard); the default limit of 10 open PRs still applies.

`:dockerfile` is now a deprecated no-op kept for compatibility; drop it from `extends`.

## Add-ons

App repos with CI add this after the default preset:

| Preset | Effect |
|---|---|
| `github>tkightly/renovate-config:ci` | Image auto-merges also wait for CI checks (the default ignores checks, since stack repos have none) |

```json
{
  "extends": [
    "github>tkightly/renovate-config",
    "github>tkightly/renovate-config:ci"
  ]
}
```

The Mend Renovate app must be installed on this repo as well as the stack repos, or private repos can't read the preset. The same goes for `tkightly/shared-workflows`, or Renovate can't see its release tags.

## PR digest

`.github/workflows/pr-digest.yml` posts every open PR across @tkightly's (non-archived) repos to Discord daily at 08:00 UTC, grouped into Renovate and other PRs, with each PR's CI state. It can also be run by hand from the Actions tab.

It needs two repo secrets:

| Secret | Value |
|---|---|
| `PR_DIGEST_TOKEN` | Fine-grained PAT for all repos, read-only: Pull requests, Contents, Commit statuses, Checks (Metadata is added automatically) |
| `PR_DIGEST_DISCORD_WEBHOOK` | Discord channel webhook URL |

Preview locally with `OWNER=tkightly python3 scripts/pr-digest.py --dry-run`.
