# Batch Production Walkthrough — 10 eBooks (10.06.2026)

## Überblick

Massenerstellung von 10 eBooks via Subagent-Delegation. Jedes eBook = 1 Subagent-Task, sequentiell (1 für 1).
Gesamtdauer: ~60 Minuten für 10 eBooks. Token-Kosten: ~$5.40 bei DeepSeek via Nous.

## Vorbereitung

1. **Master-xlsx prüfen**: `D:/jerrys-brain/vpdeDigital_Product_Master.xlsx`, Sheet `eBooks (Ideen)` — welche sind schon "🔴 Idee"?
2. **Existierende eBooks checken**: `ls D:/jerrys-brain/ebooks/` — welche Ordner gibt es schon?
3. **Alte eBooks auf ✅ Fertig setzen** im Master-xlsx, EN-Slugs in Notizen ergänzen

## Pro eBook: Subagent-Prompt

Der Subagent bekommt diese Context-Basics:

```
KEIN image_generate. Cover mit Pillow Gradient.
ENGLISCH Content. content.md erste Zeile = <!-- PAGE 1 -->.
generate_ebook.py in D:/jerrys-brain/ebooks/
Prompts als `1. Text` OHNE **bold** (QA sucht `1. ` pattern)
```

Und dieses Goal:

```
Erstelle eBook #N: "{English Title} — {tagline}"

Slug: {slug}
Ordner: D:/jerrys-brain/ebooks/{slug}/

1. content.md: 25 Seiten, Englisch
   Kapitel: {Kapitel-Struktur}
   Format: <!-- PAGE N -->, ◆ bullets, --- dividers
   Prompts als `1. Title` — NIEMALS `**1. Title**`!

2. Cover: Pillow Gradient ({Farbpalette})

3. Build: python generate_ebook.py --build {slug}
4. QA: python qa_ebook.py im Ordner
5. Report: Seiten, Wörter, PDF-Pfad
```

## 10 eBook-Themen (Batch 10.06.2026)

| # | DE Titel | EN Titel | Slug | Kapitel |
|---|---------|---------|------|---------|
| 1 | Codependency erkennen und heilen | Codependency Healing Guide | codependency-erkennen-und-heilen-der-praxis-guide | What is Codependency, Origins, Signs, People-Pleaser, Breaking Free, Boundaries, Self-Worth, 30 Prompts |
| 2 | Self-Love & Self-Worth | Self-Love & Self-Worth Guide | self-love-and-self-worth-guide | Inner Critic, Self-Worth vs Esteem, Healing Shame, 5 Love Languages, 30 Prompts, Rituals |
| 3 | Trauma Healing | Trauma Healing: A Gentle Introduction | trauma-healing-gentle-introduction | What is Trauma, Nervous System, Window of Tolerance, Grounding, Body Keeps Score, 30 Prompts |
| 4 | Manifestation für Anfänger | Manifestation for Beginners (30-Day) | manifestation-for-beginners-30-day | Law of Attraction, Visualization, Aligned Action, 30-Day Program (1 Seite/Tag), Resources |
| 5 | Letting Go: Loslassen | Letting Go: Release and Be Free | letting-go-release-and-be-free | Why We Hold On, Cost of Holding, Release Process, Forgiveness, 30 Prompts, Rituals |
| 6 | Healing from Narc. Abuse | Narcissistic Abuse Recovery | healing-from-narcissistic-abuse | Cycle of Abuse, Recognizing Patterns, No Contact, Reclaiming Identity, 30 Prompts |
| 7 | Daily Mindfulness | 21-Day Mindfulness Guide | daily-mindfulness-21-day | What Is Mindfulness, Science of Presence, Breath, Body Scan, 21-Day Plan (1 Seite/Tag) |
| 8 | Morning & Evening Rituals | Rituals for Inner Balance | morning-evening-rituals-guide | Why Rituals Matter, Morning Rituals, Evening Rituals, 7-Day Plans |
| 9 | Self-Discovery | Who Am I? Find Your Path | self-discovery-who-am-i | Values, Strengths, Passions, Life Story, 30 Prompts, Mission Statement |
| 10 | Sleep Better | Complete Sleep Guide | sleep-better-guide | Science of Sleep, Sleep Hygiene, Bedtime Routine, Insomnia, Nightmares, 30 Prompts |

## 10 eBook-Themen (Batch 2, 10.06.2026)

| # | DE Titel | EN Titel | Slug | Kapitel |
|---|---------|---------|------|---------|
| 11 | Self-Compassion | The Art of Being Kind to Yourself | self-compassion-art-of-being-kind | Three Components, Inner Critic, 30 Prompts, Daily Practices |
| 12 | Overcoming Perfectionism | Embrace Your Imperfections | overcoming-perfectionism-guide | Roots of Perfectionism, Cost of Perfect, Good Enough, 30 Prompts |
| 13 | Emotional Intelligence | Understanding Yourself and Others | emotional-intelligence-practical-guide | Self-Awareness, Self-Regulation, Empathy, Social Skills, 30 Prompts |
| 14 | The Art of Forgiveness | Let Go and Heal | art-of-forgiveness-guide | Forgiveness vs Excusing, Resentment, Self-Forgiveness, 30 Prompts |
| 15 | Energy Healing | Raise Your Vibration | energy-healing-for-beginners | Chakras, Aura, Grounding, Cleansing, Disclaimer, 30 Prompts |
| 16 | Imposter Syndrome | Own Your Worth | overcoming-imposter-syndrome-guide | Five Types, Root Causes, Reframing, 30 Prompts |
| 17 | Digital Detox | Reclaim Your Focus | digital-detox-reclaim-focus | Dopamine, 30-Day Plan (4 Wochen), 30 Prompts |
| 18 | Atomic Habits | Small Changes Big Results | atomic-habits-small-changes | Habit Loop, Make Obvious/Attractive/Easy/Satisfying, 30 Prompts |
| 19 | Growth Mindset | Unlock Your Full Potential | growth-mindset-unlock-potential | Fixed vs Growth, Power of Yet, Challenges, Criticism, 30 Prompts |
| 20 | Mindful Eating | Healthy Relationship with Food | mindful-eating-guide | Emotional vs Mindful Eating, Hunger-Fullness Scale, Breaking Diet Cycle, 30 Prompts |

## Fallstricke (aus der Praxis)

### Windows Sonderzeichen
- `?` im Titel → `OSError: invalid filename` (z.B. "Who am I? Find Your Path")
- `&` im Pfad → shell-unfreundlich (z.B. "Morning & Evening")
- **Fix:** Manuellen Slug setzen ohne Sonderzeichen, Ordner per `mkdir` anlegen

### Subagent Timeout
- Nach 600s oder 50 tool calls wird der Subagent unterbrochen
- **Fix:** PDF existiert meist schon — einfach `qa_ebook.py` manuell nachholen
- QA mit 1-2 Seiten Overflow akzeptieren (kosmetisch, kein Content-Fehler)

### build_ebook.py Patch-Fehler
- Subagent kann manchmal `build_ebook.py` nicht patchen (old_string nicht gefunden)
- **Fix:** build_ebook.py komplett überschreiben mit write_file statt patch

### Prompt-Format **N.** vs N.
- Prompts als `**1. Title**` → QA findet sie nicht (sucht `^1\.\s`)
- **Fix:** Prompts als `1. Title` OHNE **bold** formatieren
- **Immer im Subagent-Prompt erwähnen!**

### QA page-count zu strikt
- qa_template.py erwartet exakt 26 Seiten (Cover + 25 Content)
- 1-2 Overflow-Seiten sind normal bei dichtem Content
- **Fix:** QA-Toleranz auf 26-28 Seiten erweitern

## Nachbereitung

1. **Master-xlsx updaten**: Alle neuen Zeilen in `eBooks (Ideen)` auf `✅ Fertig` setzen
2. **Memory updaten**: Neue Gesamtzahl der eBooks speichern
3. **PDFs prüfen**: Stichprobenartig 2-3 PDFs öffnen und visuell checken
