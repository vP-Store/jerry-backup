# graph_query.py — Detaillierte Query-Referenz

## Standort & Nutzung

```
D:/jerrys-brain/mem0/graph_query.py          ← Python-Skript
D:/jerrys-brain/graph_query.bat              ← Windows-Shortcut (.bat)
Python: D:/jerrys-brain/mem0/venv/           ← venv mit numpy
```

Aufruf:
```bash
python /d/jerrys-brain/mem0/graph_query.py "Frage"
# oder via .bat:
graph_query "Frage"
```

## Alle Query-Typen

### 1. Deck-Liste
```
"Alle Decks" / "Welche Decks gibt es?" / "Decks hast du" / "Liste Decks"
→ 56 Decks mit 🃏-Emoji
```

### 2. Deck-Detail
```
"Was ist das Anxiety Relief Oracle?"
"Erzähl mir vom Anger Deck"  
"Zeig mir The Golden Thorn Oracle"
→ Infos + Pfad + alle Verbindungen (BELONGS_TO, SELLS, USES, HAS_THEME, etc.)
```

### 3. Verbindungen (Top-5 Nodes)
```
"Was ist mit Roacle verbunden?"
"Verbindungen von Anxiety Relief"
"Was hängt mit Beth zusammen?"
→ Top 5 Nodes + alle ihre Verbindungen nach Relation sortiert
```

### 4. Templates eines Decks
```
"Welche Templates hat das Anxiety Relief Deck?"
"Templates von Anger"
→ 22 Templates gelistet mit Dateinamen
```

### 5. Freitext-Suche
```
"Suche nach Beth" / "Such Projekt Roacle" / "Finde Grok"
→ Alle Nodes die den Suchbegriff im Label oder Title haben
```

### 6. Übersicht / Count
```
"count" / "Übersicht" / "Statistik"
→ 416 Nodes, 1993 Edges, aufgeschlüsselt nach Gruppe
```

### 7. KI-Fallback (bei unbekannten Fragen)
Zeigt Beispielfragen zur Orientierung.

## Routing-Logik (main())

Die Reihenfolge der Handler ist wichtig:
1. `count/übersicht/statistik/zahlen`
2. `alle decks/welche decks/decks gibt es/liste decks`
3. **`verbunden/verbindung/hängt mit/verknüpft/beziehungen`** — MUSS vor "was ist" kommen!
4. `was ist/wer ist/erzähl mir von/zeig mir`
5. `template AND deck`
6. `wie viele/anzahl/zahlen`
7. `suche/finde/such`
8. Fallback → Hilfe mit Beispielfragen

## Technische Details

### Wortbasierte Name-Extraktion (statt Regex)

Statt Regex-Substitution (die "den" in "verbunden" matched) nutzt das Tool einen wortweisen Ansatz:

```python
stopwords = {"was", "ist", "wie", "mit", "den", "dem", "der", "die", "das", ...}
relation_words = {"verbunden", "verbindung", "verknüpft", ...}
words = question.split()
name_words = [w for w in words if w.strip('.,!?').lower() not in stopwords 
              and w.strip('.,!?').lower() not in relation_words]
name = " ".join(name_words).strip(' ?!.,')
```

### Scoring-basiertes Deck-Ranking

```python
search_words = [w.lower() for w in deck_name.split() if len(w) > 2]
for d in decks:
    label = d.get("label", "").lower()
    score = sum(1 for w in search_words if w in label)
    if search_words[0] in label.split(" ")[:3]:
        score += 2  # Bonus: erstes Suchwort in den ersten 3 Label-Wörtern
scored.sort(key=lambda x: -x[0])  # Bestes Ergebnis zuerst
```

### Multi-Wort-Textsuche (find_by_text)

```python
words = [w.lower().strip('.,!?') for w in text.split() if len(w.strip('.,!?')) > 2]
if not words:
    words = [text.lower()]
# Matcht wenn EINES der Wörter im Label/Title vorkommt
haystack = (label + " " + title).lower()
if any(w in haystack for w in words):
    result.append(node)
```

## GraphBrain Klasse

```python
class GraphBrain:
    def __init__(self, path="D:/jerrys-brain/brain/export.json")
    def get_node(id)
    def find_by_label(label)
    def find_by_group(group)     # "Deck", "Template", "Concept", "File", etc.
    def find_by_typ(typ)         # Aus dem title-Feld extrahierter "Typ"
    def find_by_text(text)       # Multi-Wort-Suche
    def neighbors(id, relation=None)  # [(node, relation), ...]
    def summary()                # {nodes, edges, groups}
```

## Historische Fehler (nicht wiederholen)

1. **Regex-Stopword-Filter matcht "den" in "verbunden"** → auf wortbasierten Ansatz umgestiegen
2. **"was ist" matched vor "verbunden"** → Handler-Reihenfolge geändert (verbunden zuerst)
3. **Falscher Qwen-Fallback mit vollem Kontext** → Timeout (30s+) bei 80 Labels → durch Hilfe-Text ersetzt
4. **Deck-Suche ohne Ranking** → "Anger Deck" fand I AM Affirmations weil "deck" überall vorkommt → Scoring eingeführt
