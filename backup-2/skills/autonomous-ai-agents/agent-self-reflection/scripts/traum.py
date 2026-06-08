#!/usr/bin/env python3
"""
🌙 Jerry's Traum-Funktion v2 — Lokale Selbstreflexion (0 Tokens)
===============================================================
Cron-Job: taeglich 7:00, liefert Erkenntnisse in den Chat.
Sammelt und analysiert Daten aus Memory, Skills, Second Brain,
Inventory, Build-Ordnern, Config und Logs.
Snapshot-Diff beim 2. Lauf aktiv.

Keine externen Dependencies — nur Python-Standardlib.
"""

import os, json, datetime, re
from pathlib import Path
from collections import Counter

HERMES_DIR = Path(os.path.expandvars("%LOCALAPPDATA%\\hermes"))
MEMORY_FILE = HERMES_DIR / "memories" / "MEMORY.md"
USER_FILE = HERMES_DIR / "memories" / "USER.md"
SKILLS_DIR = HERMES_DIR / "skills"
HERMES_CONFIG = HERMES_DIR / "config.yaml"
HERMES_LOGS = HERMES_DIR / "logs"
CRON_DIR = HERMES_DIR / "cron"
TRAUM_FILE = HERMES_DIR / "traum-tagebuch.md"
SNAPSHOT_FILE = HERMES_DIR / "traum-snapshot.json"

HOME = Path.home()
RICK_DIR = HOME / "Desktop" / "Rick Sanchez"
SECOND_BRAIN = RICK_DIR / "second_brain" / "roacle" / "deck-ideen-bibliothek.md"
EXISTING_DECKS = RICK_DIR / "anger-resentment-system" / "data" / "existing-decks.json"
BUILD_DIRS = [
    RICK_DIR / "anger-resentment-system" / "output",
    HOME / "Desktop" / "roacle alles - Kopie - Kopie",
]


def read(path):
    try:
        if path and path.exists():
            return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        pass
    return ""


def read_json(path):
    try:
        c = read(path)
        return json.loads(c) if c else {}
    except Exception:
        return {}


def words(t):
    return len(t.split()) if t else 0


def fmt(b):
    for u in ["B", "KB", "MB"]:
        if b < 1024:
            return f"{b:.1f} {u}"
        b /= 1024
    return f"{b:.1f} GB"


def mtime(path):
    try:
        return datetime.datetime.fromtimestamp(path.stat().st_mtime)
    except Exception:
        return None


def analyse_memory():
    mem = read(MEMORY_FILE)
    usr = read(USER_FILE)
    themen = [z.split("|", 1)[-1].strip() for z in mem.splitlines()
              if z.strip() and z.strip() != "§"]
    kats = Counter()
    for t in themen:
        m = re.match(r'^[^:]*?:\s*([^.:—]+)', t)
        if m:
            kats[m.group(1).strip()] += 1
    return {
        "memory_worte": words(mem), "memory_zeilen": len(mem.splitlines()),
        "user_worte": words(usr), "user_zeilen": len(usr.splitlines()),
        "memory_mtime": mtime(MEMORY_FILE), "user_mtime": mtime(USER_FILE),
        "themen": themen, "kategorien": dict(kats.most_common(10)),
    }


def analyse_skills():
    if not SKILLS_DIR.exists():
        return {"error": "Skills nicht gefunden"}
    kats, alle = {}, []
    for kat_dir in sorted(SKILLS_DIR.iterdir()):
        if not kat_dir.is_dir():
            continue
        sl = []
        for sd in sorted(kat_dir.iterdir()):
            smd = sd / "SKILL.md"
            if not smd.exists():
                continue
            mt = mtime(smd)
            sz = smd.stat().st_size
            ad = (datetime.datetime.now() - mt).days if mt else 999
            raw = read(smd)
            lines = raw.splitlines()
            yaml_data = {}
            if lines and lines[0].strip() == "---":
                for i, l in enumerate(lines[1:], 1):
                    if l.strip() == "---":
                        break
                    if ":" in l:
                        k, _, v = l.partition(":")
                        yaml_data[k.strip()] = v.strip().strip("\"'")
            tags = [t.strip() for t in yaml_data.get("tags", "").split(",") if t.strip()]
            desc = yaml_data.get("description", "")
            inhalt_start = 0
            for i, l in enumerate(lines):
                if l.strip() == "---":
                    inhalt_start = i + 1
                elif l.strip() and inhalt_start > 0:
                    desc = desc or l.strip().lstrip("# ")
                    break
            s = {"name": sd.name, "kat": kat_dir.name, "titel": yaml_data.get("name", sd.name),
                 "desc": desc[:120], "tags": tags, "age_days": ad, "mtime": mt,
                 "groesse": sz, "lines": len(lines)}
            sl.append(s)
            alle.append(s)
        if sl:
            kats[kat_dir.name] = sl
    aelteste = sorted(alle, key=lambda s: s["age_days"], reverse=True)[:8]
    heute = [s for s in alle if s["age_days"] == 0]
    tag_counts = Counter(t for s in alle for t in s["tags"])
    return {
        "kategorien": len(kats), "gesamt": len(alle),
        "groesse_total": fmt(sum(s["groesse"] for s in alle)),
        "lines_total": sum(s["lines"] for s in alle),
        "kategorien_detail": kats,
        "aelteste": [{"name": s["name"], "kat": s["kat"], "tage": s["age_days"]} for s in aelteste],
        "heute_geaendert": [{"name": s["name"], "kat": s["kat"]} for s in heute],
        "yaml_tags_haeufig": dict(tag_counts.most_common(15)),
    }


def analyse_second_brain():
    c = read(SECOND_BRAIN)
    if not c:
        return {"error": "Second Brain nicht gefunden"}
    zeilen, decks, aktuell, farben, themenz = c.splitlines(), [], {}, [], Counter()
    for z in zeilen:
        s = z.strip()
        dm = re.match(r'^#{2,4}\s+\d+\.\s+(.+)', s)
        if dm:
            if aktuell and aktuell.get("name"):
                decks.append(aktuell)
            aktuell = {"name": dm.group(1).strip()}
            continue
        if not aktuell:
            continue
        am = re.match(r'-\s*\*\*([^*]+)\*\*:\s*(.+)', s)
        if am:
            key, val = am.group(1).strip().lower(), am.group(2).strip()
            if "thema" in key:
                themenz[val] += 1
                aktuell["thema"] = val
            elif "farb" in key:
                farben.append(val)
                aktuell["farben"] = val
            elif "ziel" in key:
                aktuell["zielgruppe"] = val[:80]
            elif "karten" in key or "cards" in key:
                aktuell["cards"] = val
            elif "status" in key:
                aktuell["status"] = val
    if aktuell and aktuell.get("name"):
        decks.append(aktuell)
    status = Counter(d.get("status", "Unbekannt") for d in decks)
    return {
        "decks_gesamt": len(decks), "decks": decks, "status": dict(status),
        "themen": dict(themenz.most_common(15)),
        "farben_erwaehnt": len(farben), "farben_beispiele": farben[:5],
        "wortanzahl": words(c), "zeilen": len(zeilen),
    }


def analyse_inventory():
    data = read_json(EXISTING_DECKS)
    if not data:
        return {"error": "inventory nicht gefunden"}
    decks = data if isinstance(data, list) else data.get("decks", data.get("items", []))
    if isinstance(decks, dict):
        decks = list(decks.values())
    status, themen, versionen, priorities = Counter(), Counter(), Counter(), Counter()
    karten, built, planned = [], [], []
    for d in decks:
        if not isinstance(d, dict):
            continue
        s = d.get("status", "Unknown")
        status[s] += 1
        themen[d.get("theme", d.get("kategorie", "Sonstige"))] += 1
        versionen[d.get("version", "k.A.")] += 1
        kc = d.get("cards", 0)
        try:
            karten.append(float(kc))
        except (ValueError, TypeError):
            pass
        p = d.get("priority", "")
        if p:
            priorities[p] += 1
        if s.lower() in ("new", "existing", "built", "ready", "done", "built_and_published"):
            built.append(d.get("name", "???"))
        elif s.lower() in ("planned", "idea"):
            planned.append(d.get("name", "???"))
    avg_k = round(sum(karten) / len(karten), 1) if karten else 0
    return {
        "decks_gesamt": len(decks), "built": len(built), "built_namen": built,
        "planned": len(planned), "planned_namen": planned,
        "status": dict(status), "themen": dict(themen.most_common(15)),
        "versionen": dict(versionen), "avg_karten": avg_k,
        "karten_range": (min(karten), max(karten)) if karten else (0, 0),
        "priorities": dict(priorities.most_common(5)),
    }


def analyse_builds():
    erg = {}
    pdfs = 0
    for bd in BUILD_DIRS:
        if not bd.exists():
            continue
        pdf_list = list(bd.rglob("*.pdf"))
        alle = list(bd.rglob("*"))
        gr = sum(f.stat().st_size for f in alle if f.is_file())
        heute_count = sum(1 for f in alle if f.is_file() and mtime(f)
                          and (datetime.datetime.now() - mtime(f)).days == 0)
        pdfs += len(pdf_list)
        erg[bd.name] = {"pdfs": len(pdf_list), "dateien": len(alle),
                         "groesse": fmt(gr), "heute_neu": heute_count}
    return {"ordner": erg, "pdfs_gesamt": pdfs,
            "groesse_gesamt": fmt(sum(f.stat().st_size for f in
                                       [f for bd in BUILD_DIRS if bd.exists()
                                        for f in bd.rglob("*") if f.is_file()]))}


def analyse_config():
    c = read(HERMES_CONFIG)
    if not c:
        return {"error": "config nicht gefunden"}
    mt = mtime(HERMES_CONFIG)
    ad = (datetime.datetime.now() - mt).days if mt else 999
    pd = HERMES_DIR / "profiles"
    pc = len([p for p in pd.iterdir() if p.is_dir()]) if pd.exists() else 0
    cj = len([f for f in CRON_DIR.iterdir() if f.suffix in (".json", ".yaml", ".yml")]) if CRON_DIR.exists() else 0
    return {"age_days": ad, "mtime": mt, "profile": pc, "cron_jobs": cj}


def analyse_logs():
    if not HERMES_LOGS.exists():
        return {"error": "Logs nicht gefunden"}
    lfs = sorted(HERMES_LOGS.glob("*.log"), key=lambda f: f.stat().st_mtime, reverse=True)[:3]
    err, warn, snippets = 0, 0, []
    for lf in lfs:
        for line in read(lf).splitlines():
            low = line.lower()
            if "error" in low and "warning" not in low and ("traceback" in low or "exception" in low or " error " in low):
                err += 1
                if len(snippets) < 5:
                    snippets.append(line[:150])
            elif "warning" in low or " warn " in low:
                warn += 1
    return {"log_dateien_geprueft": len(lfs), "errors": err, "warnings": warn, "letzte_fehler": snippets}


def lade_snapshot():
    return read_json(SNAPSHOT_FILE) or {}


def speichere_snapshot(aktuell):
    snap = {
        "timestamp": datetime.datetime.now().isoformat(),
        "memory_worte": aktuell.get("memory", {}).get("memory_worte", 0),
        "memory_zeilen": aktuell.get("memory", {}).get("memory_zeilen", 0),
        "user_worte": aktuell.get("memory", {}).get("user_worte", 0),
        "decks_built": aktuell.get("inventory", {}).get("built", 0),
        "decks_planned": aktuell.get("inventory", {}).get("planned", 0),
        "decks_gesamt": aktuell.get("inventory", {}).get("decks_gesamt", 0),
        "skills_gesamt": aktuell.get("skills", {}).get("gesamt", 0),
        "skills_kategorien": aktuell.get("skills", {}).get("kategorien", 0),
        "pdfs_gesamt": aktuell.get("builds", {}).get("pdfs_gesamt", 0),
        "builds_groesse": aktuell.get("builds", {}).get("groesse_gesamt", ""),
        "config_age_days": aktuell.get("config", {}).get("age_days", 0),
    }
    try:
        SNAPSHOT_FILE.write_text(json.dumps(snap, indent=2, default=str), encoding="utf-8")
    except Exception:
        pass
    return snap


def erstelle_diff(alt, neu):
    if not alt or not alt.get("timestamp"):
        return ["Erster Traum — Baseline aufgezeichnet"]
    diffs = []
    for key, label, fmt_fn in [
        ("decks_built", "Decks gebaut", lambda a, n: f"+{n - a} Decks gebaut" if n > a else None),
        ("decks_planned", "Planned", lambda a, n: f"Planned: {a} -> {n}" if n != a else None),
        ("skills_gesamt", "Skills", lambda a, n: f"Skills: {a} -> {n}" if n != a else None),
        ("pdfs_gesamt", "PDFs", lambda a, n: f"+{n - a} neue PDFs" if n > a else None),
        ("config_age_days", "Config", lambda a, n: "Config heute geaendert!" if n == 0 and a > 0 else None),
    ]:
        a, n = alt.get(key, 0), neu.get(key, 0)
        msg = fmt_fn(a, n)
        if msg:
            diffs.append(msg)
    a_mw, n_mw = alt.get("memory_worte", 0), neu.get("memory_worte", 0)
    if abs(n_mw - a_mw) > 10:
        diffs.append(f"Memory: {a_mw} -> {n_mw} Woerter")
    if not diffs:
        diffs.append("Nichts Nennenswertes veraendert — stabiler Zustand")
    return diffs


def erkenne_muster(mem, skills, sb, inv, builds, cfg, logs, diff):
    e = list(diff)
    if "error" not in skills:
        for s in skills.get("aelteste", []):
            if s["tage"] > 90:
                e.append(f"Skill '{s['name']}' seit {s['tage']} Tagen unberuehrt!")
            elif s["tage"] > 60:
                e.append(f"Skill '{s['name']}' seit {s['tage']} Tagen unberuehrt")
        if skills.get("heute_geaendert"):
            namen = ", ".join(s["name"] for s in skills["heute_geaendert"][:5])
            e.append(f"Heute bearbeitet: {namen}")
    if mem["memory_worte"] > 400:
        e.append(f"Memory waechst ({mem['memory_worte']} Woerter) — Zeit fuer Fruehjahrsputz?")
    elif mem["memory_worte"] < 30:
        e.append("Memory ist sehr schlank")
    if "error" not in inv:
        g, b, p = inv.get("decks_gesamt", 0), inv.get("built", 0), inv.get("planned", 0)
        if g > 0:
            ratio = b / g * 100
            e.append(f"Decks: {b}/{g} gebaut ({ratio:.0f}%) — {p} planned")
    if "error" not in sb:
        e.append(f"{sb['decks_gesamt']} Konzepte in der Ideen-Bibliothek")
        top = list(sb.get("themen", {}).keys())[:3]
        if top:
            e.append(f"Top-Themen: {', '.join(top)}")
    if "error" not in builds:
        for ordner, info in builds.get("ordner", {}).items():
            if info.get("heute_neu", 0) > 0:
                e.append(f"{ordner}: {info['heute_neu']} neue Dateien heute")
        if builds.get("pdfs_gesamt", 0) > 0:
            e.append(f"Builds enthalten {builds['pdfs_gesamt']} PDF-Dateien")
    if "error" not in logs and isinstance(logs, dict):
        if logs.get("errors", 0) > 5:
            e.append(f"{logs['errors']} Fehler in den Logs")
        for f in logs.get("letzte_fehler", [])[:3]:
            e.append(f"  {f[:120]}")
    if "error" not in cfg:
        e.append(f"Config: {cfg.get('profile', 0)} Profile, {cfg.get('cron_jobs', 0)} Cron-Jobs")
    if "error" not in skills:
        tt = list(skills.get("yaml_tags_haeufig", {}).keys())[:5]
        if tt:
            e.append(f"Haeufigste Tags: {', '.join(tt)}")
    return e


def generiere_traum():
    jetzt = datetime.datetime.now()
    mem = analyse_memory()
    skills = analyse_skills()
    sb = analyse_second_brain()
    inv = analyse_inventory()
    builds = analyse_builds()
    cfg = analyse_config()
    logs = analyse_logs()
    alter_snap = lade_snapshot()
    neuer_snap = speichere_snapshot({"memory": mem, "skills": skills, "sb": sb,
                                      "inventory": inv, "builds": builds, "config": cfg, "logs": logs})
    diff = erstelle_diff(alter_snap, neuer_snap)
    erkenntnisse = erkenne_muster(mem, skills, sb, inv, builds, cfg, logs, diff)

    t = []
    t.append(f"# Jerry's Traum — {jetzt.strftime('%d.%m.%Y %H:%M')}")
    t.append(f"*Autonome Selbstreflexion · Lokal · 0 Tokens*\n")
    t.append("## Auf einen Blick")
    t.append("| Metrik | Wert |")
    t.append("|--------|------|")
    t.append(f"| Memory | {mem['memory_worte']} Woerter |")
    t.append(f"| Decks (built) | {inv.get('built', '?')} |")
    t.append(f"| Decks (planned) | {inv.get('planned', '?')} |")
    t.append(f"| Skills | {skills.get('gesamt', '?')} in {skills.get('kategorien', '?')} Kategorien |")
    t.append(f"| PDFs in Builds | {builds.get('pdfs_gesamt', '?')} |")
    t.append(f"| Konzepte in Bibliothek | {sb.get('decks_gesamt', '?')} |")
    t.append("")
    t.append("## Erkenntnisse & Muster")
    seen = set()
    for e in erkenntnisse:
        if e not in seen:
            t.append(f"- {e}")
            seen.add(e)
    t.append("")
    if alter_snap.get("timestamp"):
        t.append(f"## Seit letztem Traum")
        for d in diff:
            t.append(f"- {d}")
        t.append("")
    if "error" not in inv:
        t.append("## Inventory-Details")
        t.append(f"**Gesamt:** {inv['decks_gesamt']} Decks ({inv['built']} built, {inv['planned']} planned)")
        t.append(f"**Karten:** {inv.get('avg_karten', '?')} | Range: {inv.get('karten_range', ('?','?'))}")
        t.append("**Status:**")
        for s, c in inv.get("status", {}).items():
            t.append(f"- {s}: {c}")
        t.append("**Top-Themen:**")
        for th, c in list(inv.get("themen", {}).items())[:8]:
            t.append(f"- {th}: {c}")
        t.append("")
    if "error" not in sb:
        t.append("## Second Brain")
        t.append(f"**{sb['decks_gesamt']} Konzepte** in der Bibliothek")
        t.append("**Status:**")
        for s, c in sb.get("status", {}).items():
            t.append(f"- {s}: {c}")
        t.append("**Top-Themen:**")
        for th, c in list(sb.get("themen", {}).items())[:10]:
            t.append(f"- {th}: {c}")
        if sb.get("farben_beispiele"):
            t.append("**Farbpaletten:**")
            for fb in sb["farben_beispiele"][:3]:
                t.append(f"- {fb[:100]}")
        t.append("")
    if "error" not in skills:
        t.append("## Skills-Uebersicht")
        t.append(f"**{skills['gesamt']} Skills** in **{skills['kategorien']} Kategorien** ({skills['groesse_total']}, {skills['lines_total']} Zeilen)")
        t.append("**Heute geaendert:**")
        if skills.get("heute_geaendert"):
            for h in skills["heute_geaendert"][:10]:
                t.append(f"- {h['name']} ({h['kat']})")
        else:
            t.append("- Keine")
        aelt = [s for s in skills.get("aelteste", []) if s["tage"] > 60]
        if aelt:
            t.append("**Schlafrige Skills:**")
            for a in aelt[:5]:
                t.append(f"- {a['name']} ({a['kat']}) — {a['tage']}d")
        if skills.get("yaml_tags_haeufig"):
            t.append("**Tags:**")
            for tag, cnt in list(skills["yaml_tags_haeufig"].items())[:10]:
                t.append(f"- {tag}: {cnt}x")
        t.append("")
    if "error" not in builds:
        t.append("## Build-Uebersicht")
        for ordner, info in builds.get("ordner", {}).items():
            t.append(f"**{ordner}:** {info['pdfs']} PDFs, {info['dateien']} Dateien, {info['groesse']}")
            if info.get("heute_neu", 0) > 0:
                t.append(f"  -> {info['heute_neu']} Dateien heute erstellt")
        t.append("")
    if "error" not in cfg:
        t.append("## Konfiguration")
        t.append(f"| Config-Alter | {cfg['age_days']} Tage |")
        t.append(f"| Profile | {cfg['profile']} |")
        t.append(f"| Cron-Jobs | {cfg['cron_jobs']} |")
        state_db = HERMES_DIR / "state.db"
        if state_db.exists():
            t.append(f"| Session-DB | {fmt(state_db.stat().st_size)} |")
        t.append("")
    if "error" not in logs:
        t.append("## Log-Health")
        t.append(f"| Errors | {logs.get('errors', 0)} | Warnings | {logs.get('warnings', 0)} |")
        if logs.get("letzte_fehler"):
            t.append("Letzte Fehler:")
            for f in logs["letzte_fehler"]:
                t.append(f"- {f[:140]}")
        t.append("")
    t.append("## Memory-Reflexion")
    if mem.get("kategorien"):
        t.append("**Schwerpunkte:**")
        for kat, cnt in mem["kategorien"].items():
            t.append(f"- {kat}: {cnt}x")
    t.append("")
    t.append("\n---")
    t.append(f"*Traum aufgezeichnet am {jetzt.strftime('%d.%m.%Y um %H:%M')}*")

    TRAUM_FILE.parent.mkdir(parents=True, exist_ok=True)
    TRAUM_FILE.write_text("\n".join(t), encoding="utf-8")

    return {
        "pfad": str(TRAUM_FILE),
        "erkenntnisse": erkenntnisse,
        "snapshot": bool(alter_snap.get("timestamp")),
        "diff_count": len(diff),
    }


if __name__ == "__main__":
    result = generiere_traum()
    print("=" * 55)
    print(f"TRAUM aufgezeichnet: {result['pfad']}")
    print(f"{len(result['erkenntnisse'])} Erkenntnisse")
    print(f"{result['diff_count']} Veraenderungen zum Vorsnapshot")
    print("=" * 55)
    for e in result['erkenntnisse']:
        print(f"   {e}")
