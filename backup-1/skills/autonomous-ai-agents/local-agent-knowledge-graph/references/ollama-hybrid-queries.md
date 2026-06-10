# Ollama Hybrid Query Pattern (Stand Juni 2026)

## Problem
Qwen2.5:7b auf Ollama hat nur 32K Context — zu wenig fuer einen vollen Hermes-Subagent (64K Minimum). Trotzdem soll der Knowledge Graph lokal und kostenlos abfragbar sein.

## Loesung: Zweistufiger Hybrid
1. **Python liest export.json** → 0 Tokens, 100% praezise
2. **Ollama fasst zusammen** → lokal, ~60 Tokens, ~4-6s

## Code-Template
```python
import json, urllib.request

# Stufe 1: Graphen mit Python lesen (0 Tokens)
with open(r'D:/jerrys-brain/brain/export.json') as f:
    data = json.load(f)

# Daten aufbereiten
decks = [n.get('label','?') for n in data['nodes'] if n.get('group') == 'Deck']
edge_types = set(e.get('label') for e in data['edges'])
top_connections = {}
# ... beliebige Python-Analyse

# Stufe 2: Ollama Zusammenfassung (lokal)
payload = {
    'model': 'qwen2.5:7b',
    'prompt': f'Ergebnisse: {len(decks)} Decks, {len(edge_types)} Edge-Typen. Kurze Analyse.',
    'stream': False
}
req = urllib.request.Request('http://localhost:11434/api/generate',
    data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'})
resp = json.loads(urllib.request.urlopen(req, timeout=120).read())
print(resp.get('response','?'))
```

## Performance
- 419 Nodes / 1995 Edges → Python: <0.1s → Ollama: 4-6s
- ~61 Tokens pro Zusammenfassung
- Modell wird nach Inaktivitaet entladen (erster Aufruf + Model Loading)

## Wann Python pur (ohne Ollama)
- Strukturelle Fragen: "Wieviele Decks ohne Template?"
- Reine Zahlen/Fakten: Python ist 100% zuverlaessig
- Filter/Suche: NetworkX queries

## Wann mit Ollama
- Zusammenfassungen: "Was faellt auf?"
- Kategorisierung: "Welche Decks passen zu Thema X?"
- Schnelle natuersprachliche Antwort statt Zahlenkolonne
