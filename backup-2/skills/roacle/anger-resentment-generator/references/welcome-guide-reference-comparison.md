# Welcome Guide: Reference HTML vs v5 Generated PDFs

**Datum:** 2026-06-05  
**Referenz:** `anger-resentment-html/01_WelcomeGuide.html` (Claude-handcrafted)  
**Gegenüber:** ffc/ Deck-Welcome-PDFs (v5 Generator)

## 1. Seitenformat (Page Size)

| Quelle | Page Size (pts) | Format |
|--------|----------------|--------|
| Referenz-HTML | 794×1123px CSS | A4 (210×297mm) |
| Money Wound | **420×596** | **A5 ❌** |
| Shadow Self | 596×843 | A4 ✅ |
| Abandonment | 596×843 | A4 ✅ |
| Cycle Breaker | 596×843 | A4 ✅ |

**Bug:** Money Wound Welcome ist A5 statt A4. Wahrscheinlich falsche page_spec im Generator für dieses Deck.

## 2. Cover Design Variationen

### Referenz (Soll):
```
A   H e a l i n g   O r a c l e   D e c k
──────────────────────────────────────────
The Anger & Resentment Release
Oracle
28 Cards to Free Your Heart
──────────────────────────────────────────
W e l c o m e     G u i d e

[vpdedigital · Instant Digital Download]
```

### Money Wound (ffc):
```
A   H e a l i n g   O r a c l e   D e c k
──────────────────────────────────────────
The Money Wound Healing Oracle Oracle  ← "Oracle" doppelt!
28 Cards to Heal Your Relationship with Money
──────────────────────────────────────────
W e l c o m e     G u i d e

[vpdedigital · Instant Digital Download]
```

**Bug:** "Oracle Oracle" — Parser fügt zweiten "Oracle" suffix obwohl Titel bereits "Oracle" endet.

### Shadow Self (ffc):
```
M  E  E  T  ·  U  N  D  E  R  S  T  A  N  D  ·  R  E  C  L  A  I  M  ·  I  N  T  E  G  R  A  T  E  ·  B  E  W  H  O  L  E
The Shadow Self Healing Oracle
28 Cards to Welcome Your Hidden Self
W  E  L  C  O  M  E  G  U  I  D  E

[v p d e d i g i t a l]
```

**Abweichung:** Anderes Eyebrow-Format (Keywords statt "A Healing Oracle Deck"). Anderes Branding-Format (gespacete Buchstaben).

### Abandonment (ffc):
```
R E C O G N I Z I N G  T H E  W O U N D  ·  T H E  F E A R  &  I T S  F A C E S  ·  T U R N I N G  T O W A R D  H E A L I N G  ·  B O U N D A R I E S  &  B E L O N G I N G  ·  I N T E G R A T I O N  &  W H O L E N E S S
The Abandonment Wound Healing Oracle
28 Cards of Sacred Wisdom
W  E  L  C  O  M  E  G  U  I  D  E

[v p d e d i g i t a l]
```

**Abweichung:** Eyebrow = alle 5 Theme-Namen. Subtitle "28 Cards of Sacred Wisdom" (generisch).

### Cycle Breaker (ffc):
```
A W A K E N I N G  T O  T H E  P A T T E R N S  ·  H O N O R I N G  T H E  R O O T S  ·  G E N T L E  S E P A R A T I O N  ·  B R E A K I N G  T H E  C H A I N  ·  A  N E W  L E G A C Y
The Cycle Breaker Oracle
28 Cards of Sacred Wisdom
W  E  L  C  O  M  E  G  U  I  D  E

[v p d e d i g i t a l]
```

**Abweichung:** Eyebrow = alle 5 Theme-Namen. Subtitle und Branding identisch mit Abandonment.

## 3. Willkommensbrief — Länge und Personalisierung

| Deck | Brief-Länge | Ansprache | Spezifisch? |
|------|------------|-----------|-------------|
| **Referenz** | 260 Wörter (4 Absätze) | "Dear One Carrying Anger," | ✅ Ja — anger-spezifisch |
| Money Wound | ~150 Wörter | "Dear Brave Heart," | ⚠️ Teilweise |
| Shadow Self | ~160 Wörter | Keine direkte Anrede | ⚠️ Teilweise |
| Abandonment | **~15 Wörter** (1 Satz) | "Dear Seeking Heart, Welcome. We are so glad you are here" | ❌ Nein, COPY-PASTE |
| Cycle Breaker | **~15 Wörter** (1 Satz) | "Dear Brave Heart, Welcome. We are so glad you are here" | ❌ Nein, COPY-PASTE |

**Kritisch:** Abandonment & Cycle Breaker haben IDENTISCHEN Willkommenstext. Das ist ein Copy-Paste-Fehler — jedes Deck braucht einen eigenen Brief.

## 4. Steps (Beginning Your Practice / How to Use)

### Referenz (5 Steps, themenspezifisch):
1. **When anger arises** → "Draw from Honouring Your Anger first..."
2. **To understand the root** → "...draw from Understanding the Root"
3. **Safe expression** → "Use the Expressing Safely cards..."
4. **For long-held resentment** → "Work through Releasing Resentment cards..."
5. **When ready for peace** → "The Making Peace cards are for when..."

### Abandonment & Cycle Breaker (4 Steps, generisch, identisch):
1. Draw one card daily
2. Work through one theme at a time
3. Use the REFLECT questions
4. There is no wrong way

### Money Wound (5 Steps, semi-spezifisch):
1. Create a Safe Space
2. Hold the Question
3. Draw with intention
4. Journal your insights
5. Trust the process

## 5. Dekorative Elemente

| Element | Referenz | ffc PDFs |
|---------|----------|----------|
| Große Blobs auf Cover | ✅ Tan (#C8B49A), 420px + 340px | ❌ Nicht sichtbar |
| Blobs auf Letter-Seite | ✅ Tan (#C8B49A), 320px + 260px | ❌ Nicht sichtbar |
| Blaugraue Blobs auf Divider | ✅ (#B8C0CC), 480px + 280px | ❌ Nicht sichtbar |
| Dekorative Divider-Seite | ✅ Seite 3 nur Blobs + Footer | ❌ Seite 3 = Content |
| Horizontale Rules (hr) | ✅ Dünn (#D8CECC) | Teilweise |

**Frage:** Sind die Blobs im PDF nur unsichtbar per Textextraktion, oder fehlen sie wirklich? Visuelle Prüfung nötig.

## 6. Footer / Branding

| Deck | Footer auf Letter-Seite | Brand auf Cover |
|------|------------------------|-----------------|
| Referenz | "The Anger & Resentment Release Oracle" (italic, #9A8C84) | "vpdedigital · Instant Digital Download" |
| Money Wound | "Money Wound Healing Oracle" (doppelt) | "vpdedigital · Instant Digital Download" |
| Shadow Self | Kein Footer sichtbar | "v p d e d i g i t a l" |
| Abandonment | Kein Footer sichtbar | "v p d e d i g i t a l" |

## 7. Zusammenfassung der Prioritäten

1. 🔴 **"Oracle Oracle" Duplikat-Fix** — Parser muss prüfen ob Titel bereits "Oracle" enthält
2. 🔴 **A5 statt A4** — Immer explizite A4 page_spec setzen, nie default lassen
3. 🟡 **Generische Briefe ersetzen** — Jedes Deck braucht eigenen Welcome-Brief (aus supplemental-content.json)
4. 🟡 **Blobs hinzufügen** — Dekorative Circles aus Referenz übernehmen
5. 🟡 **Einheitliches Cover** — Immer "A Healing Oracle Deck" als Eyebrow, nie Theme-Namen
6. 🟡 **Theme-spezifische Steps** — Steps sollten auf die 5 Themes des Decks verweisen
7. 🟡 **Dekorative Divider-Seite** — Seite 3 sollte Design-Seite sein, nicht Content
8. 🟢 **Branding vereinheitlichen** — Immer "vpdedigital · Instant Digital Download"
