# 5 Workflows Built — June 9, 2026

Created during the "alles einstellen" session. All stored as JSON in `D:\\jerrys-brain\\n8n-workflows\\`.

## 1. 🩺 Service Health Check (ID=10)
- **Trigger:** Every 2 hours
- **Nodes:** Schedule → HTTP (Dashboard) + HTTP (Graphen) + HTTP (Ollama)
- **Purpose:** Pings all local services, logs failures
- **Status:** ✅ Working

## 2. 🔄 Daily Brain Backup (ID=20)
- **Trigger:** Daily ~04:00
- **Nodes:** Schedule → Code (git commit+push via `child_process`) + Code (copy DB via `child_process`)
- **Purpose:** Git backup of jerrys-brain + n8n SQLite DB copy
- **Status:** ✅ Working (was broken — originally used `executeCommand` which doesn't exist in n8n 2.25.6, replaced with Code nodes 09.06.2026)
- **Code node JS (git):**
  ```javascript
  const { execSync } = require('child_process');
  try {
    const out = execSync('cd /d/jerrys-brain && git add -A 2>&1 && git commit --allow-empty -m "n8n auto-backup" 2>&1 && git push 2>&1', {encoding:'utf8', timeout:30000});
    return [{json: {success: true, output: out.trim()}}];
  } catch(e) {
    return [{json: {success: false, error: e.message}}];
  }
  ```
- **Code node JS (DB copy):**
  ```javascript
  const { execSync } = require('child_process');
  const date = new Date().toISOString().slice(0,10);
  try {
    execSync('copy /y "C:\\Users\\kevin\\.n8n\\database.sqlite" "D:\\jerrys-brain\\backups\\n8n-db-' + date + '.sqlite" 2>&1', {encoding:'utf8', timeout:10000});
    return [{json: {success: true, backup: 'n8n-db-' + date + '.sqlite'}}];
  } catch(e) {
    return [{json: {success: false, error: e.message}}];
  }
  ```

## 3. 🤖 Ollama Chat (ID=60 — rebuilt, originally ID=30)
- **Trigger:** Webhook POST `/ollama-chat`
- **Nodes:** Webhook → Code Node (calls Ollama `/api/chat`)
- **Purpose:** Exposes local qwen2.5:7b as an API endpoint
- **Status:** ⚠️ Intermittent "Error in workflow" — root cause unclear. Try: open in UI → "Execute workflow" → call `/webhook-test/ollama-chat`.
- **Code node JS:**
  ```javascript
  const http = require('http');
  const message = $input.first().json.body.message || 'Hallo';
  const postData = JSON.stringify({
    model: 'qwen2.5:7b', stream: false,
    messages: [{ role: 'user', content: message }]
  });
  const options = {
    hostname: 'localhost', port: 11434, path: '/api/chat', method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(postData) }
  };
  const response = await new Promise((resolve, reject) => {
    const req = http.request(options, (res) => {
      let data = '';
      res.on('data', (chunk) => data += chunk);
      res.on('end', () => { try { resolve(JSON.parse(data)); } catch(e) { reject(e); } });
    });
    req.on('error', reject);
    req.write(postData);
    req.end();
  });
  return [{ json: { antwort: response.message ? response.message.content : JSON.stringify(response) } }];
  ```

## 4. 📊 Dashboard Auto-Refresh (ID=50)
- **Trigger:** Every 30 minutes
- **Nodes:** Schedule → HTTP (Dashboard ping)
- **Purpose:** Keeps Streamlit dashboard from going idle
- **Status:** ✅ Working

## 5. 📦 Etsy Order Monitor (ID=40)
- **Trigger:** Every 30 minutes
- **Nodes:** Schedule → HTTP (Etsy API with Header Auth) → Code (summarize results)
- **Purpose:** Checks for new paid receipts
- **Status:** ✅ Working (Notify node was `executeCommand` — replaced with Code node 09.06.2026)
- **Code node JS (formerly Notify):**
  ```javascript
  const data = $input.first().json;
  const count = Array.isArray(data) ? data.length : (data.results ? data.results.length : 0);
  return [{json: {checked: true, receipts: count, message: 'Etsy check done - ' + count + ' receipts'}}];
  ```
- **Credential:** Header Auth — `x-api-key: j83vnud247ozqgtr7bngfurj`
- **Credential ID:** `svTclpeoPsVwqLEm`

## Etsy Credential Details
- **Type:** `httpHeaderAuth` (Header Auth)
- **Header Name:** `x-api-key`
- **Header Value:** `j83vnud247ozqgtr7bngfurj`
- **Etsy Shop ID:** 66093609 (vpdeDigital)
- **API Key (full):** `j83vnud247ozqgtr7bngfurj:59wp21bybb`
- **Etsy API URL:** `https://openapi.etsy.com/v3/application/shops/66093609/receipts`
- **Query params:** `limit=5`, `was_paid=true`

## Changelog
- **09.06.2026 15:30:** Replaced all `executeCommand` nodes in workflows 20 and 40 with Code nodes (`require('child_process')`). Original JSON imports used `executeCommand` which doesn't exist in n8n 2.25.6.
- **09.06.2026 15:00:** Ollama Chat rebuilt 3 times — original `lmChatOllama` chain (broken), then HTTP Request with body params (form-urlencoded issue), then Code node with `$http.post()` (intermittent failure), finally Code node with native `http` module.
