# Etsy OAuth Token Refresh — Dashboard Data Fetching

Etsy API v3 access tokens expire after **3600 seconds (1 hour)**. Refreshing is
automatic but requires the refresh token to still be valid.

## Token Storage

```json
{
  "access_token": "1244715612.ixle7Nr4h...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "1244715612.jUPWTN6y...",
  "api_key": "keystring:shared_secret"
}
```

Stored at: `D:/jerrys-brain/data/credentials/etsy_token.json`

## Refresh Script

```python
import json, time
from urllib.request import Request, urlopen
from urllib.parse import urlencode

TOKEN_PATH = Path("D:/jerrys-brain/data/credentials/etsy_token.json")
API_KEY = "j83vnud247ozqgtr7bngfurj"  # keystring

def refresh():
    data = json.loads(TOKEN_PATH.read_text())
    params = urlencode({
        "grant_type": "refresh_token",
        "client_id": API_KEY,
        "refresh_token": data["refresh_token"],
    }).encode()
    req = Request("https://api.etsy.com/v3/public/oauth/token",
                  data=params,
                  headers={"Content-Type": "application/x-www-form-urlencoded"})
    resp = urlopen(req, timeout=15)
    new = json.loads(resp.read().decode())
    data["access_token"] = new.get("access_token", data["access_token"])
    data["refresh_token"] = new.get("refresh_token", data["refresh_token"])
    data["expires_in"] = new.get("expires_in", 3600)
    data["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    TOKEN_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return data["access_token"]
```

## Auto-Refresh on 401

In data-fetching code, catch HTTP 401 with "expired" or "invalid_token" in the body
and auto-refresh before retrying:

```python
def api_get(url, headers):
    try:
        resp = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=15)
        return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:200]
        if e.code == 401 and ("expired" in body or "invalid_token" in body):
            refresh()  # Refresh and update token file
            new_token = json.loads(TOKEN_PATH.read_text())["access_token"]
            headers["Authorization"] = f"Bearer {new_token}"
            resp = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=15)
            return json.loads(resp.read().decode())
        return {"error": f"HTTP {e.code}: {body}"}
```

## API Endpoints for Dashboard Data

### Shop Info
```
GET /v3/application/shops/{shop_id}
Headers: x-api-key: {keystring}:{secret}, Authorization: Bearer {token}
```

### Active Listings
```
GET /v3/application/shops/{shop_id}/listings
Headers: same as above
```

### Receipts (Sales)
```
GET /v3/application/shops/{shop_id}/receipts
Headers: same as above
```

### Auth Header Format
Both headers are required:
- `x-api-key: {keystring}:{shared_secret}` (e.g. `j83vnud247ozqgtr7bngfurj:59wp21bybb`)
- `Authorization: Bearer {access_token}` (from token file, refreshed hourly)

## Pitfalls

- **Token file location changes:** The file was originally at `inventory/etsy_token.json`
  (relative path in a different project). It has since been copied to
  `D:/jerrys-brain/data/credentials/etsy_token.json`. Always use the absolute path.
- **`x-api-key` header format:** Must be `keystring:shared_secret` with a colon separator,
  NOT just the keystring alone.
- **Refresh token may expire too:** If a refresh token hasn't been used in 90+ days,
  Etsy may invalidate it. In that case, full re-authorization via OAuth PKCE is needed.
- **Rate limits:** Etsy API has rate limits. The `data_fetcher.py` pattern caches
  responses for 5 minutes (300s TTL) to avoid hitting limits.
