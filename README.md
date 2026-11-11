# renovate-config

Shared [Renovate](https://docs.renovatebot.com/) preset for the compose stacks and apps Arcane deploys.

Each stack repo extends it from its own `renovate.json`:

```json
{ "extends": ["github>tkightly/renovate-config"] }
```

- Minor and patch image bumps auto-merge, only between 22:00 Friday and 08:00 Saturday London time (each merge redeploys its stack); majors open a PR.
- PRs that need review are assigned to @tkightly, who is also requested as a reviewer; auto-merged ones aren't (`assignAutomerge` defaults to false and covers both).
- Dockerfile `FROM` tags, Go modules and npm packages are updated too.
- Non-major Go and npm bumps are grouped into one PR per manager and auto-merge between 22:00 Saturday and 08:00 Sunday, only once CI checks pass; a repo without CI gets the PR to review instead.
- `registry.internal.taucetifive.com` images are skipped (versioned by their own CI).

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

The Mend Renovate app must be installed on this repo as well as the stack repos, or private repos can't read the preset.
