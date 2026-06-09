# Session DB Maintenance — Cleanup & Optimization

Hermes speichert alle Sessions in einer SQLite-Datenbank (`state.db`). Über Wochen/Monate kann diese stark anwachsen — insbesondere durch TUI-Sessions mit vielen Nachrichten. Eine verwaiste/große DB beeinträchtigt session_search, cron-Job-Performance und allgemeine Reaktionszeit.

## Messbare Wirkung

| Vor Cleanup | Nach Cleanup | Ersparnis |
|-------------|--------------|-----------|
| 237 MB | 26.2 MB | **210 MB (89%)** |
| 6.188 Messages (non-cron) | 1.678 (nur cron) | 4.510 gelöscht |
| 70+ User-Sessions | 0 User-Sessions | Alle gelöscht |

## Cleanup-Strategien (von schonend bis radikal)

### 1️⃣ Alte Sessions per CLI löschen (schonend)

```bash
# Nach Alter — löscht alles älter als 30 Tage
hermes sessions prune --older-than 30 --yes

# Nach Quelle — nur TUI-Sessions (behält cron, whatsapp, cli)
hermes sessions prune --older-than 7 --source tui --yes

# Nach Quelle + Alter kombinieren
hermes sessions prune --older-than 14 --source tui --yes
hermes sessions prune --older-than 14 --source whatsapp --yes
```

**Limitation:** `--older-than N` zählt ab heute Mitternacht. Sessions von heute kannst du nicht per `--older-than 0` erwischen — die müssen einzeln gelöscht werden.

### 2️⃣ Einzelne Sessions löschen

```bash
# Session-ID aus `hermes sessions list` ermitteln
hermes sessions list

# Löschen
hermes sessions delete <session_id>
```

### 3️⃣ Radikal: Alle User-Sessions via SQLite löschen

Wenn alle nicht-cron Sessions weg sollen (z.B. nach einem großen Memory-Refresh):

```bash
# Path zum state.db ermitteln
# Windows: ~/AppData/Local/hermes/state.db
# Linux:   ~/.hermes/state.db

python3 -c "
import sqlite3
db = r'C:\Users\<user>\AppData\Local\hermes\state.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# Anzahl checken
cur.execute('SELECT source, COUNT(*) FROM sessions GROUP BY source')
for row in cur.fetchall():
    print(f'{row[0]}: {row[1]} sessions')

# User-Sessions löschen (alle außer cron)
cur.execute('DELETE FROM sessions WHERE source != \"cron\"')
print(f'Gelöscht: {cur.rowcount} Sessions')

# Auch die zugehörigen Messages löschen
cur.execute('''
    DELETE FROM messages WHERE session_id NOT IN 
    (SELECT id FROM sessions WHERE source = \"cron\")
''')
print(f'Gelöscht: {cur.rowcount} Messages')

conn.commit()
conn.close()
"
```

⚠️ **Vorsicht:** Cron-Job-Sessions sind System-Sessions. Lösche sie nicht — sie enthalten Lauf-Protokolle und Konfigurationen.

### 4️⃣ DB optimieren (FTS Merge + VACUUM)

Nach dem Löschen sollte die DB optimiert werden, damit SQLite den freigewordenen Speicherplatz tatsächlich freigibt:

```bash
# Hermes CLI — macht FTS Merge + VACUUM
hermes sessions optimize
```

Das komprimiert die Volltext-Indizes (FTS) und gibt ungenutzten Speicherplatz an das Dateisystem zurück.

### 5️⃣ Verifizieren

```bash
# Prüfen welche Sessions übrig sind
hermes sessions list

# DB-Größe prüfen
ls -lh ~/AppData/Local/hermes/state.db
# Oder Windows:
ls -lh /c/Users/<user>/AppData/Local/hermes/state.db
```

## Wann welcher Ansatz?

| Situation | Ansatz |
|-----------|--------|
| Normale Wartung (monatlich) | `hermes sessions prune --older-than 30` |
| Viel gechattet, DB >100 MB | `prune --older-than 7` + `optimize` |
| Kompletter Memory-Refresh | SQLite radikal + optimize |
| Cron-Jobs liefern nicht mehr | DB-Größe checken → ggf. cleanup |
| vor/nach Backup | Immer vor Backup optimieren (kleineres Backup) |

## Pitfalls

- **`hermes sessions list` zeigt nur ~30 Einträge**, auch wenn hunderte existieren. Für eine vollständige Liste: SQLite direkt abfragen (`SELECT COUNT(*) FROM sessions`).
- **`prune` mit `--older-than 0` erwischt heutige Sessions nicht** — die werden erst morgen früh als "1 Tag alt" erkannt. Heutige Sessions einzeln löschen oder per SQLite.
- **Messages-Tabelle kann riesig sein** — das Löschen von Sessions allein gibt wenig Speicher frei. Erst die zugehörigen Messages löschen macht den Unterschied.
- **`VACUUM` braucht doppelten Speicherplatz temporär** — bei einer 200MB DB kurzzeitig ~400MB. Stelle sicher, dass genug Plattenplatz frei ist.
- **Kein Backup nötig bei prune/delete** — Sessions sind Chat-Verläufe, keine Konfiguration. Cron-Jobs bleiben erhalten.
