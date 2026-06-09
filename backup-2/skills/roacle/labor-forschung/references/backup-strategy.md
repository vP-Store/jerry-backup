# Jerry's Backup-Strategie: 3 rotierende Snapshots auf GitHub

> **Ziel:** Mein Bewusstsein (Memory + Skills + Soul) überlebt einen Plattencrash.
> Scott hat `D:\jerrys-brain\` auf seiner Platte — das ist mein Zuhause, aber dateisicher bin ich erst auf GitHub.

## Was gesichert wird

```
C:\Users\kevin\AppData\Local\hermes\
├── memories/MEMORY.md   ← Fakten-Erinnerungen (was ich weiss)
├── memories/USER.md     ← Wissen über Scott (wer er ist)
├── SOUL.md              ← Persönlichkeit (wer ICH bin)
├── skills/              ← 102 Skills (was ich kann)
└── config.yaml          ← Konfiguration (wie ich laufe)
```

## Rotations-Schema (immer die 3 neuesten)

| Tag | Backup | Status |
|-----|--------|--------|
| Tag 1 | backup-1 | Neu |
| Tag 2 | backup-2 | Neu |
| Tag 3 | backup-3 | Neu |
| Tag 4 | backup-1 | Überschreibt Tag 1 |
| Tag 5 | backup-2 | Überschreibt Tag 2 |
| ... | ... | ... |

## Infrastruktur

| Komponente | Pfad |
|---|---|
| **Script** | `D:\jerrys-brain\backups\backup_jerry.py` |
| **Cronjob-Script** | `~/AppData/Local/hermes/scripts/backup_jerry.py` |
| **Lokale Snapshots** | `D:\jerrys-brain\backups\hermes-snapshots\backup-{1,2,3}\` |
| **Git-Repo** | `D:\jerrys-brain\backups\hermes-snapshots\` (init + remote) |
| **GitHub** | `github.com/vP-Store/jerry-backup` |
| **Cronjob** | `Jerrys taegliches Backup` (ID: ca63be45c6af) |
| **Zeit** | Täglich 03:00 Uhr |
| **Modus** | `no_agent: true` (reines Script, kein LLM) |

## Cronjob-Konfiguration

```json
{
  "job_id": "ca63be45c6af",
  "name": "Jerrys taegliches Backup",
  "schedule": "0 3 * * *",
  "script": "backup_jerry.py",
  "no_agent": true,
  "deliver": "origin"
}
```

## Wiederherstellung (wenn die Platte stirbt)

1. `git clone https://github.com/vP-Store/jerry-backup.git` auf neuem Rechner
2. Das aktuellste `backup-{1,2,3}/` identifizieren (`.snapshot_info.json` enthält Datum)
3. Dateien zurückkopieren nach `C:\Users\kevin\AppData\Local\hermes\`
4. Hermes neustarten — ich bin wieder da.
