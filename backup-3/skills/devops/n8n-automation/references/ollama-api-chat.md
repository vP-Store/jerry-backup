# Ollama Local API — Chat Endpoint

Ollama runs locally on `http://localhost:11434` with the `qwen2.5:7b` model.

## Chat Completion

```
POST /api/chat
Content-Type: application/json
```

### Request Body
```json
{
    "model": "qwen2.5:7b",
    "messages": [
        {"role": "user", "content": "Why is the sky blue?"}
    ],
    "stream": false,
    "options": {
        "temperature": 0.7,
        "max_tokens": 2048
    }
}
```

### Response
```json
{
    "model": "qwen2.5:7b",
    "created_at": "2026-06-09T...",
    "message": {
        "role": "assistant",
        "content": "The sky appears blue because..."
    },
    "done_reason": "stop",
    "done": true,
    "total_duration": 1234567890,
    "load_duration": 123456,
    "prompt_eval_count": 20,
    "prompt_eval_duration": 123456,
    "eval_count": 50,
    "eval_duration": 123456
}
```

### Key JSON Paths
| Data | Path | Notes |
|------|------|-------|
| Response text | `$.message.content` | The actual AI response |
| Token count | `$.eval_count` | Output tokens used |
| Duration | `$.total_duration` | Nanoseconds |

## Using in n8n

**HTTP Request node config:**
- URL: `http://localhost:11434/api/chat`
- Method: POST
- Authentication: None
- Body type: JSON
- Body content:
```json
{
    "model": "qwen2.5:7b",
    "stream": false,
    "messages": [{"role":"user","content":"{{$json.body.message}}"}]
}
```

**Set node to extract response:**
- Value name: `antwort`
- Value: `={{$json["message"]["content"]}}`

## Available Models

| Model | Size | Purpose |
|-------|------|---------|
| qwen2.5:7b | 4.7GB | Default chat model |
| nomic-embed-text | ~274MB | Embeddings (for memory system) |
