---
name: github-workflows
description: "Consolidated GitHub operations: auth setup, PR lifecycle, code review, issues management, and repo management. Absorbed 5 narrow skills (github-auth, github-code-review, github-issues, github-pr-workflow, github-repo-management). Every section shows gh CLI first, then curl fallback."
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, git, pr, code-review, issues, repo-management, auth]
    related_skills: [github-code-review, requesting-code-review, codebase-inspection]
---

# GitHub Workflows — Consolidated

This umbrella skill covers all common GitHub operations. It absorbed five narrower skills (`github-auth`, `github-code-review`, `github-issues`, `github-pr-workflow`, `github-repo-management`) — those files are archived; their content is preserved here.

Every section shows the **`gh` CLI** way first, then the **`git` + `curl`** fallback for machines without `gh`.

## Section 1: Authentication

### Detection Flow

```bash
# Check gh auth status
gh auth status 2>/dev/null && echo "gh authenticated" || echo "gh not authenticated"

# Check git remote
git remote get-url origin 2>/dev/null | grep -q "github.com" && echo "GitHub remote found"

# Check git credentials
git config --global user.name
git config --global user.email
```

### Setup via gh CLI (Recommended)

```bash
gh auth login
# Interactive: select HTTPS → paste token or browser login
```

### Setup via HTTPS Token

```bash
git config --global credential.helper store
git remote set-url origin https://USERNAME:TOKEN@github.com/OWNER/REPO.git
```

### Setup via SSH Key

```bash
ssh-keygen -t ed25519 -C "your-email" -f ~/.ssh/id_ed25519 -N ""
cat ~/.ssh/id_ed25519.pub
# Add to github.com/settings/keys
git remote set-url origin git@github.com:OWNER/REPO.git
```

### Detection Fallback (curl)

```bash
# Test token via API (no gh)
curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user
```

## Section 2: Pull Request Lifecycle

### Create Branch and Commit

```bash
git checkout -b feature-branch
# ...make changes...
git add -A && git commit -m "feat: description"
git push -u origin feature-branch
```

### Open PR

```bash
# gh CLI
gh pr create --title "Title" --body "Description" --base main

# curl fallback
curl -s -X POST https://api.github.com/repos/OWNER/REPO/pulls \
  -H "Authorization: token $GITHUB_TOKEN" \
  -d '{"title":"Title","body":"Description","head":"feature-branch","base":"main"}'
```

### Check CI Status

```bash
gh pr checks
# or: gh run list --limit 5
```

### Merge PR

```bash
gh pr merge --squash --delete-branch
# or: gh pr merge --merge
```

## Section 3: Code Review

Review local changes or open PRs.

### Review Local Changes

```bash
git diff --cached          # Staged changes
git diff                   # Unstaged changes
git diff HEAD~1 HEAD      # Last commit
```

### Review Open PR

```bash
gh pr view 123             # View PR summary
gh pr diff 123             # Get PR diff
gh pr review 123 --approve
gh pr review 123 --request-changes --body "Reason"
```

### Post Inline Comments

```bash
# Create a review with inline suggestions
gh pr review 123 --body "General feedback" \
  --comments '{"path":"src/file.py","line":42,"body":"Suggestion here"}'
```

## Section 4: Issues Management

### Create Issue

```bash
gh issue create --title "Bug: X" --body "Steps to reproduce..."

# curl fallback
curl -s -X POST https://api.github.com/repos/OWNER/REPO/issues \
  -H "Authorization: token $GITHUB_TOKEN" \
  -d '{"title":"Bug: X","body":"Steps...","labels":["bug"]}'
```

### List/Search Issues

```bash
gh issue list --label bug --assignee @me
gh issue list --state closed --limit 20
gh search issues "error message" --repo OWNER/REPO

# curl fallback
curl -s "https://api.github.com/repos/OWNER/REPO/issues?labels=bug&state=open" \
  -H "Authorization: token $GITHUB_TOKEN"
```

### Triage

```bash
gh issue comment 123 --body "Looking into this"
gh issue edit 123 --add-label "needs-info"
gh issue close 123 --comment "Fixed in #456"
```

## Section 5: Repository Management

### Create Repository

```bash
gh repo create my-new-repo --public --clone
# or: gh repo create my-new-repo --private
```

### Fork Repository

```bash
gh repo fork OWNER/REPO --clone
```

### Clone Repository

```bash
gh repo clone OWNER/REPO
# or: git clone https://github.com/OWNER/REPO.git
```

### Manage Remotes

```bash
git remote add upstream https://github.com/OWNER/REPO.git
git fetch upstream
git rebase upstream/main
```

### List/Manage Releases

```bash
gh release list --limit 10
gh release create v1.0.0 --title "v1.0.0" --notes "Release notes here"
```

### Manage Secrets

```bash
gh secret set MY_SECRET --body "value"
gh secret list
```

### GitHub Pages Deployment

Deploy a static site (HTML, docs, Linktree, landing page) to GitHub Pages.

#### 1. Create Repo + Push Content

```bash
gh repo create my-site --public --clone
cd my-site
cp /path/to/index.html ./
git add index.html
git commit -m "Initial site"
git push
```

#### 2. Enable GitHub Pages via API

The `gh api` command needs **nested JSON** for the `source` object. Use the `--input` heredoc pattern — bare `-f` flags cannot express nested objects:

```bash
gh api repos/OWNER/REPO/pages -X POST --input - <<'EOF'
{"source":{"branch":"main","path":"/"}}
EOF
```

The response includes the Pages URL in the `html_url` field:
```json
{"html_url":"https://OWNER.github.io/REPO/", ...}
```

For an existing repo that already has content, use `PUT` (update) instead of `POST` (create):
```bash
gh api repos/OWNER/REPO/pages -X PUT --input - <<'EOF'
{"source":{"branch":"main","path":"/"}}
EOF
```

#### 3. Verify Deployment

GitHub Pages takes ~15-30 seconds to build. Do NOT trust `web_extract` or `web_search` immediately — they can show a stale 404 for up to a minute after the API returns `201 Created`. Instead:

```bash
# Quick health check via curl (returns 200 when live)
curl -s -o /dev/null -w "%{http_code}" "https://OWNER.github.io/REPO/"

# Then visually confirm with browser_navigate to catch title/content issues
browser_navigate(url="https://OWNER.github.io/REPO/")
```

The HTTP 200 from curl is the trustable signal. `web_extract` shows content from a stale cache layer during the first deploy — use `browser_navigate` for final visual verification.

## Common Pitfalls

1. **gh CLI not installed** — every command above has a curl fallback; use it when `gh` isn't available
2. **TOKEN in URL leaks** — `git remote set-url origin https://TOKEN@github.com/...` keeps the token in git config; use `credential.helper` or SSH instead
3. **PR from a fork** — CI runs on the fork, not upstream; may need `--head` syntax
4. **Large repos** — `gh pr diff 123` can time out on repos with thousands of changed files; paginate or use `git` directly
5. **Rate limiting** — unauthenticated API calls are limited to 60/hr; always authenticate

## Related Skills

- **`codebase-inspection`** — LOC analysis with pygount (separate skill, not absorbed)
- **`requesting-code-review`** — Pre-commit verification pipeline (different domain; this skill covers PR review on GitHub)
