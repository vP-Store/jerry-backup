# Pinterest Best Practices 2026 — Research Notes

## Source: Levee Road Studio (April 2023, confirmed 2026)
URL: https://leveeroadstudio.com/hashtags-on-pinterest/

### Hashtags: OFFICIELL NICHT EMPFOHLEN
- Pinterest Help Desk (2021): "Hashtags have not been proven to be a valuable tool hence we do not recommend using them."
- Pinterest Rep, Idea Ads Webinar (2022): "Hashtags aren't really a prevalent thing on Pinterest... stay away from hashtags because it's not an authentic functionality."
- February 2022: Pinterest removed all mention of hashtags from official Creative Best Practices page.
- April 2023: Clickability reinstated via Shuffles integration, but this does NOT change the recommendation — still no value for keyword ranking.

### Was stattdessen
- Keywords in natürlichen Sätzen einweben (3-4 pro Satz)
- Lesbare Sätze, kein Keyword-Stuffing
- Zukunfts-sicher: funktioniert auch wenn Pinterest Hashtags wieder abschafft

## Pinterest Pin Technical Specs
- **Format**: 2:3 (1000×1500px empfohlen)
- **Max file size**: 10MB (JPEG) or 10MB (PNG)
- **Title**: ~40-50 chars optimal
- **Description**: 150-300 chars
- **Link**: Max 500 chars

## API v5 Notes
- Base URL: https://api.pinterest.com/v5/
- Rate Limit: ~100 requests/hour standard
- Auth: Bearer Token in Header
- Pin creation: POST /pins
- Board listing: GET /boards
- Required scopes for posting: pins:write
- Image can be sent as URL or base64 data
