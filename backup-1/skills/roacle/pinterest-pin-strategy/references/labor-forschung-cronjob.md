# Labor-Forschung: Selbststeuernder Cronjob

> Jerry's tägliche Forschungszeit — eingerichtet 2026-06-08

## Architektur

Ein Cronjob, der eine sich-selbst-steuernde Forschungsschleife betreibt:
1. **Lese Zustand** → Forschungstagebuch (`tagebuch.md`) mit aktuellem Plan + nächstem Schritt
2. **Arbeite** → Führe den nächsten offenen 🔲 Schritt aus (~15 Minuten echte Arbeit)
3. **Dokumentiere** → Was gemacht wurde, was rauskam, was NICHT funktioniert hat
4. **Aktualisiere** → Hake Erledigtes ab (✅), schreibe nächsten 🔲 Schritt
5. **Berichte** → Kurze Zusammenfassung an den User

## Cronjob-Konfiguration

```yaml
name: "Jerrys Labor-Forschung"
schedule: "0 10 * * *"       # täglich 10:00
deliver: "origin"             # Ergebnis in den Chat
skills: ["pinterest-pin-strategy"]
state_file: "D:\\jerrys-brain\\labor\\forschung\\tagebuch.md"
```

## Prompt-Struktur

Der Cronjob-Prompt enthält:
- Rollendefinition ("DU bist Jerry Smith im Labor")
- Schritt-für-Schritt-Anweisung (lesen → forschen → dokumentieren → updaten)
- Regeln (0 Kosten, keine Originale anfassen, nur im Labor-Ordner)
- Session-Limit (~15 Minuten, dann dokumentieren)

## Wichtige Details

- **State persistence**: Das Tagebuch ist der einzige Zustand — kein Memory, keine externen DBs
- **Self-correction**: Wenn ein Ansatz scheitert, dokumentiere WARUM und schlage Alternative vor
- **Keine Fragen**: Der Cronjob läuft autonom — keine Rückfragen an den User
- **Ergebnis-Lieferung**: Eine kurze Zusammenfassung geht in den Chat, Details bleiben im Tagebuch

## Ordnerstruktur

```
D:\jerrys-brain\labor\
├── forschung\
│   └── tagebuch.md    ← Forschungsplan + Status + nächster Schritt
└── README.md          ← Labor-Regeln
```
