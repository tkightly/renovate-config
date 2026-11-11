"""Post a digest of open PRs across the owner's repos to a Discord webhook.

Env: GH_TOKEN (read access to PRs on every repo), DISCORD_WEBHOOK_URL,
OWNER. Pass --dry-run to print the messages instead of posting them.
"""

import json
import os
import subprocess
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone

QUERY = """
query($q: String!, $after: String) {
  search(query: $q, type: ISSUE, first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes {
      ... on PullRequest {
        number title url createdAt isDraft
        author { login }
        repository { name }
        commits(last: 1) { nodes { commit { statusCheckRollup { state } } } }
      }
    }
  }
}
"""

CI_ICONS = {"SUCCESS": "✅", "FAILURE": "❌", "ERROR": "❌", "PENDING": "⏳", "EXPECTED": "⏳"}
DISCORD_LIMIT = 2000


def fetch_prs(owner):
    prs, after = [], None
    while True:
        args = ["gh", "api", "graphql", "-f", f"query={QUERY}",
                "-f", f"q=is:pr is:open archived:false user:{owner}"]
        if after:
            args += ["-f", f"after={after}"]
        # gh exits non-zero on any GraphQL error, even when the rest of the
        # response came back, so keep the data and report what was denied
        result = subprocess.run(args, capture_output=True, text=True)
        response = json.loads(result.stdout) if result.stdout.strip() else {}
        for error in response.get("errors", []):
            print(f"GraphQL error at {'.'.join(map(str, error.get('path', [])))}: {error['message']}", file=sys.stderr)
        if not (response.get("data") or {}).get("search"):
            sys.exit(f"PR search failed: {result.stderr.strip()}")
        search = response["data"]["search"]
        prs += [pr for pr in search["nodes"] if pr and pr.get("repository")]
        if not search["pageInfo"]["hasNextPage"]:
            return prs
        after = search["pageInfo"]["endCursor"]


def format_pr(pr, now):
    commits = (pr.get("commits") or {}).get("nodes") or [{}]
    rollup = (commits[0].get("commit") or {}).get("statusCheckRollup")
    ci = CI_ICONS.get(rollup["state"], "") if rollup else ""
    age = (now - datetime.fromisoformat(pr["createdAt"].replace("Z", "+00:00"))).days
    draft = " (draft)" if pr["isDraft"] else ""
    # <> around the URL stops Discord unfurling a preview for every link
    return f"- [#{pr['number']}](<{pr['url']}>) {pr['title']}{draft} · {age}d {ci}".rstrip()


def build_lines(prs):
    now = datetime.now(timezone.utc)
    sections = {"Renovate": defaultdict(list), "Other": defaultdict(list)}
    for pr in prs:
        section = "Renovate" if (pr["author"] or {}).get("login") == "renovate" else "Other"
        sections[section][pr["repository"]["name"]].append(pr)

    lines = [f"**{len(prs)} open PRs** · {now:%a %d %b}"]
    for title in ("Other", "Renovate"):
        repos = sections[title]
        if not repos:
            continue
        lines += ["", f"__{title} ({sum(map(len, repos.values()))})__"]
        for repo in sorted(repos):
            lines.append(f"**{repo}**")
            lines += [format_pr(pr, now) for pr in sorted(repos[repo], key=lambda p: p["number"])]
    return lines


def chunk(lines):
    messages, current = [], ""
    for line in lines:
        if current and len(current) + len(line) + 1 > DISCORD_LIMIT:
            messages.append(current)
            current = ""
        current = f"{current}\n{line}" if current else line
    return messages + [current] if current else messages


def post(webhook, content):
    body = json.dumps({"content": content, "allowed_mentions": {"parse": []}}).encode()
    request = urllib.request.Request(webhook, body, {"Content-Type": "application/json", "User-Agent": "pr-digest"})
    urllib.request.urlopen(request).close()


def main():
    prs = fetch_prs(os.environ["OWNER"])
    if not prs:
        print("No open PRs; nothing to post")
        return
    messages = chunk(build_lines(prs))
    dry_run = "--dry-run" in sys.argv
    for message in messages:
        if dry_run:
            print(message, end="\n\n")
        else:
            post(os.environ["DISCORD_WEBHOOK_URL"], message)
    print(f"{'Would post' if dry_run else 'Posted'} {len(prs)} PRs in {len(messages)} message(s)")


if __name__ == "__main__":
    main()
