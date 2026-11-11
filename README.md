# renovate-config

Shared [Renovate](https://docs.renovatebot.com/) preset for the compose stacks Arcane deploys.

Each stack repo extends it from its own `renovate.json`:

```json
{ "extends": ["github>tkightly/renovate-config"] }
```

- Minor and patch image bumps auto-merge, only on Saturdays between 00:00 and 06:00 London time (each merge redeploys its stack); majors open a PR.
- PRs that need review are assigned to @tkightly, who is also requested as a reviewer; auto-merged ones aren't (`assignAutomerge` defaults to false and covers both).
- `registry.internal.taucetifive.com` images are skipped (versioned by their own CI).

## Add-ons

App repos add these after the default preset:

| Preset | Effect |
|---|---|
| `github>tkightly/renovate-config:dockerfile` | Also updates Dockerfile `FROM` tags |
| `github>tkightly/renovate-config:packages` | Also updates Go modules and npm packages (implies `:dockerfile`); non-major bumps are grouped into one PR per manager and auto-merge on Sundays between 00:00 and 06:00 |
| `github>tkightly/renovate-config:ci` | Auto-merges only once CI checks pass (the default ignores checks, since stack repos have none) |

```json
{
  "extends": [
    "github>tkightly/renovate-config",
    "github>tkightly/renovate-config:dockerfile",
    "github>tkightly/renovate-config:packages",
    "github>tkightly/renovate-config:ci"
  ]
}
```

The Mend Renovate app must be installed on this repo as well as the stack repos, or private repos can't read the preset.
