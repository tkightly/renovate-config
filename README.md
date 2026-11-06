# renovate-config

Shared [Renovate](https://docs.renovatebot.com/) preset for the compose stacks Arcane deploys.

Each stack repo extends it from its own `renovate.json`:

```json
{ "extends": ["github>tkightly/renovate-config"] }
```

- Minor and patch image bumps auto-merge; majors open a PR.
- Jellyfin and gluetun always open a PR.
- PRs that need review are assigned to @tkightly; auto-merged ones aren't (`assignAutomerge` defaults to false).
- `registry.internal.taucetifive.com` images are skipped (versioned by their own CI).

The Mend Renovate app must be installed on this repo as well as the stack repos, or private repos can't read the preset.
