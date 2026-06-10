# Etsy API Token Auto-Refresh

Etsy API tokens expire after **3600s (1 hour)**. This pattern auto-refreshes using the stored refresh token.

## Token File Structure (`etsy_token.json`)

```json
{
  "access_token": "1244715612.xxx...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "1244715612.yyy...",
  "api_key": "your-keystring:your-shared-secret"
}
```

## Refresh Script

```python
import json, time
from urllib.request import Request, urlopen
from urllib.parse import urlencode

ETSY_TOKEN_PATH = Path("path/to/etsy_token.json")
ETSY_API_KEY = "your-keystring"

def refresh_etsy_token():
    data = json.loads(ETSY_TOKEN_PATH.read_text())
    refresh_token = data.get("refresh_token", "")
    
    params = urlencode({
        "grant_type": "refresh_token",
        "client_id": ETSY_API_KEY,
        "refresh_token": refresh_token,
    }).encode()
    
    req = Request(
        "https://api.etsy.com/v3/public/oauth/token",
        data=params,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    resp = urlopen(req, timeout=15)
    new_data = json.loads(resp.read().decode())
    
    data["access_token"] = new_data.get("access_token", data["access_token"])
    data["refresh_token"] = new_data.get("refresh_token", data["refresh_token"])
    data["expires_in"] = new_data.get("expires_in", 3600)
    ETSY_TOKEN_PATH.write_text(json.dumps(data, indent=2))
    return True
```

## Auto-Refresh on 401

In your API client, catch `HTTPError` with code 401 and body containing "expired" or "invalid_token", then call `refresh_etsy_token()` and retry the original request.

## Etsy API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /v3/application/shops/{shop_id}` | Shop info |
| `GET /v3/application/shops/{shop_id}/receipts` | Sales/receipts |
| `GET /v3/application/shops/{shop_id}/listings` | All listings |
| `POST /v3/application/shops/{shop_id}/listings` | Create listing |
| `POST /v3/application/shops/{shop_id}/listings/{id}/images` | Upload image |

**Auth headers:** `x-api-key: {keystring}:{shared_secret}` + `Authorization: Bearer {access_token}`
