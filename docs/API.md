# Search API reference

The local base URL is `http://127.0.0.1:8090`. [Download the OpenAPI specification](openapi.json). The local console runs every search against the same HTTP endpoint that Postman uses.

| GET route | Access | Returns |
| --- | --- | --- |
| / | Public | HTML search console |
| /health | Public | HTTP 200 and a ready status after startup |
| /openapi.json | Public | OpenAPI specification |
| /v1/lots | Bearer token | A JSON object with items and next_cursor |

### Example request in PowerShell

Start the app, open **API access** and copy the bearer token. In a second PowerShell terminal run the commands below. The prompt accepts the local session token.

```powershell
$token = Read-Host "Local bearer token"
$headers = @{ Authorization = "Bearer $token" }
$url = "http://127.0.0.1:8090/v1/lots?q=basmati&state=Punjab&sort=price_asc&limit=3"
$first = Invoke-RestMethod -Uri $url -Headers $headers
$first.items | Select-Object id, crop, variety, state, display
if ($first.next_cursor) {
    $second = Invoke-RestMethod -Uri ($url + "&cursor=" + $first.next_cursor) -Headers $headers
    $second.items | Select-Object id, crop, variety, state, display
}
```

| Parameter | Meaning |
| --- | --- |
| q | All case-insensitive words must match the FTS index. It covers crop, variety, market, state and producer group. |
| crop, state | Exact case-insensitive filters after normalising spaces. |
| sort | newest (default), oldest, price_asc or price_desc. |
| limit | Integer from 1 to 100, default 20. |
| cursor | Opaque signed value from the last page. Keep the same query, filters and sort. A null cursor means the last page. |

Search terms and filters accept English letters, digits and spaces, up to 80 characters after normalisation. Every supported parameter can appear once. Blank fields should be omitted. A valid filter with no matches returns HTTP 200 and an empty array.

Each item includes id, crop, variety, state, market, producer, kg, arrived (Unix seconds), and price_paise (integer paise per quintal). The display object formats quantity, rupees and IST arrival time. For example, 12345678 paise displays as ₹1,23,456.78. The raw fields support accurate comparisons in client applications.

### Errors

All errors use the same envelope. A request without a valid token returns HTTP 401 with the following body.

```json
{"error":{"code":"unauthorized","message":"Provide a valid bearer token"}}
```

Invalid filters, sort values, limits or cursors return 400. Unknown endpoints return 404, unsupported methods return 405, and a temporary database problem returns 503.
