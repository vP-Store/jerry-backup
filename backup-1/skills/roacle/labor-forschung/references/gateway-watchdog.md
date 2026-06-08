# Gateway-Watchdog: Vor jeder WhatsApp/Lieferung prüfen

> Scott kriegt Labor-Zusammenfassungen per WhatsApp (06:00).
> Wenn der Gateway tot ist, kommt nichts an — und er steht auf ohne Nachricht.

## Standard-Check (im Prompt des Cronjobs)

```python
# Schritt 1: Status prüfen
terminal(command="hermes gateway status")
# Ausgabe sollte "running" + "pid" enthalten

# Schritt 2: Falls tot, neustarten
terminal(command="hermes gateway restart")
time.sleep(5)
# Schritt 3: Verifizieren
terminal(command="hermes gateway status")
```

## Wann ausführen

- **Labor-Cronjob** (06:00) — VOR der Zusammenfassung
- **Gmail Cleanup** (06:00) — nach dem Sortieren
- **Jeder Cronjob der deliver:"all" nutzt** — prüfe vor dem Abschluss

## Woran erkennst du dass der Gateway läuft?

Die Ausgabe von `hermes gateway status` muss enthalten:
- `"running"` (irgendwo im Text)
- `"pid"` (irgendwo im Text)

Fehlt eines davon → restart.

## Häufige Probleme

| Symptom | Ursache | Fix |
|---------|---------|-----|
| Gateway läuft, aber WhatsApp kommt nicht an | Gateway läuft schon seit Stunden, Platform-Adapter disconnected | restart + 5s warten + nochmal prüfen |
| `hermes gateway restart` schlägt fehl | Port belegt oder Berechtigungen | `hermes gateway stop` + 5s + `hermes gateway start` |
