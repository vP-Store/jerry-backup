# Pinterest API Integration for Roacle Oracle Decks

## Setup Requirements

1. **Pinterest Developer App** at https://developers.pinterest.com/apps/
2. **Privacy Policy URL** — required by Pinterest to create an app
   - See `references/github-pages-privacy-policy.md` for hosting one on GitHub Pages
3. **Access Token** with scopes: `boards:read`, `boards:write`, `pins:read`, `pins:write`

## App Creation Steps

1. Go to https://developers.pinterest.com/apps/ → **Create new app**
2. App Name: e.g. `Roacle Oracle Pins`
3. About: `Automated pin creation for oracle decks`
4. Privacy Policy URL → **Use the already-hosted policy: `https://vp-store.github.io/roacle-privacy/`**
   - This is hosted on GitHub Pages for user vP-Store, repo: `vP-Store/roacle-privacy`
   - Contains both German (Datenschutzerklärung) and relevant policy info for Pinterest compliance
   - The repo was created via `gh repo create vP-Store/roacle-privacy --public`
   - The file is `index.html` with the company name "Roacle Oracle Decks" as Pinterest requires
5. After creation → **Generate token** with appropriate scopes
6. Copy the access token and provide it to Jerry

**Note:** The privacy policy is already set up. If Pinterest rejects it, check that the URL returns HTTP 200 (not 404) — GitHub Pages may take a few minutes to propagate after creation.

## Pin Content Template

Each pin should include:
- **Title**: Engaging oracle deck title (e.g. "The Self-Compassion Oracle — 28 Gentle Cards for Healing")
- **Description**: 2-3 sentences about the deck, what it helps with, gentle tone
- **Hashtags**: #oraclecards #oracledeck #healing #selfcompassion #traumainformed #gentlehealing #spiritualtools
- **Link**: Etsy listing URL for the deck
- **Image**: Card image from `images/card_01.png` etc. (or generated preview)

## Token Security

The access token must be stored securely — the user provides it once and it persists for the session. Never log or display the full token.

## Pin Creation via API

Once the token is configured, use Python with `requests` to create pins:

```python
import requests

PIN_URL = "https://api.pinterest.com/v5/pins"
headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

# Pin body
data = {
    "board_id": "your-board-id",
    "title": "Pin Title",
    "description": "Pin description with #hashtags",
    "link": "https://etsy.com/listing/...",
    "media_source": {
        "source_type": "image_url",
        "url": "https://...image-url..."
    }
}

resp = requests.post(PIN_URL, json=data, headers=headers)
```

## Known Limitations

- Pinterest API rate limits: 100 requests per user per hour for v5 API
- Image URL must be publicly accessible (not local file path)
- Board ID is specific to each Pinterest board — get via `GET /v5/boards`
