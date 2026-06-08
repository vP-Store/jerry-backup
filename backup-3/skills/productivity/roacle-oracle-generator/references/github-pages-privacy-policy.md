# Host a Privacy Policy on GitHub Pages (Windows)

Use this when a 3rd-party service (Pinterest, Etsy, etc.) requires a Privacy Policy URL.

## Prerequisites

- GitHub account
- Windows machine (this workflow is Windows-specific)

## Step 1: Install GitHub CLI (gh) on Windows

```bash
# Using winget (pre-installed on Windows 10/11)
winget install --id GitHub.cli -e --accept-package-agreements
```

## Step 2: Auth via Device Flow

```bash
export PATH="$PATH:/c/Program Files/GitHub CLI"
gh auth login --hostname github.com --git-protocol https --web
# → Note the one-time code: XXXX-XXXX
# → Open https://github.com/login/device in browser, enter code
```

**PATH note**: git-bash (MSYS) does NOT have `/c/Program Files/GitHub CLI` in PATH by default. Always prepend it or use the full path.

Verify auth: `gh auth status` → should show "Logged in to github.com account YOURNAME"

## Step 3: Create Repo + Push HTML

```bash
cd ~
mkdir roacle-privacy && cd roacle-privacy
git init
```

Create `index.html` with your privacy policy content.

```bash
git config user.email "your@email.com"
git config user.name "YOURNAME"
git add index.html
git commit -m "Privacy Policy for Pinterest app"
gh repo create YOURNAME/roacle-privacy --public --description "Privacy Policy"
git remote add origin https://YOURNAME:$(gh auth token)@github.com/YOURNAME/roacle-privacy.git
git push origin master
```

## Step 4: Enable GitHub Pages (Legacy, Branch-Based)

Delete any existing Pages config first, then create with legacy source:

```bash
gh api repos/YOURNAME/roacle-privacy/pages -X DELETE
gh api repos/YOURNAME/roacle-privacy/pages -X POST --input - <<< '{"source":{"branch":"master","path":"/"}}'
```

This creates a **legacy-mode** Pages site serving directly from the `master` branch root. The `build_type` will be `"legacy"` (not `"workflow"`).

## Step 5: Wait + Verify

After ~30-60 seconds, the URL is live:
```
https://YOURNAME.github.io/roacle-privacy/
```

Verify: `curl -s -o /dev/null -w "%{http_code}" https://YOURNAME.github.io/roacle-privacy/`
→ Should return `200`

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `gh` not found in git-bash | `export PATH="$PATH:/c/Program Files/GitHub CLI"` |
| `gh: command not found` after install | Close + reopen terminal, or re-export PATH |
| Pages returns 404 | Wait ~1 minute for propagation; check `gh api repos/YOURNAME/roacle-privacy/pages` for `status: null` (pending) |
| `build_type: workflow` (not legacy) | Delete + recreate via API as shown in Step 4 |
| Wrong default branch | GitHub uses `master` for new repos with old user config. Use `master` for push. |
| `Failed to push` | Add token to remote URL as shown in Step 3 |

## Privacy Policy Content

The privacy policy must include:
- Business name (match Pinterest app name)
- Contact email
- Statement about what data is collected via the Pinterest integration
- Legal basis (Art. 6 GDPR for EU users)
- User rights
- Date of last update

Write in German (for German-market apps) or bilingual.
