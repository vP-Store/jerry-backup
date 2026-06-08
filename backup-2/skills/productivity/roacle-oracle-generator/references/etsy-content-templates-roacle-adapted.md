# Roacle Content Templates (adapted from Etsy 52-card system)

## Source
Adapted from `Desktop/etsy` production pipeline (content-templates.md + build_pdfs.py). 
All templates rewritten for Roacle's gentle, trauma-informed tone and 33-card (28+5) format.

## Roacle Bundle Structure (6 files)

| # | File | Tone | Pages |
|---|------|------|-------|
| 1 | Etsy Listing.txt | Warm, inviting, sales-oriented | Plain text |
| 2 | Welcome Guide (.md + .pdf) | Gentle, welcoming, educational | 1-2 |
| 3 | Gentle Ritual Companion (.md + .pdf) | Sacred, practice-oriented | 2-3 |
| 4 | 30-Day Gentle Recovery Journal (.md + .pdf) | Daily nurturing prompts | 32-34 |
| 5 | Closing Blessing & Thank You (.md + .pdf) | Poetic, tender closing | 1 |
| 6 | Main Product / Guidebook (.md + .pdf) | Full card text content | ~15 |

## Template: Welcome Guide (1-2 pages)

```
HEADER: page_header(img, d, "Welcome", "Your gentle journey with [DECK NAME] begins here")

OPENING QUOTE (framed, centred, soft italic):
  "[A gentle quote matching the deck's healing theme]"
  — Roacle

INTRO PARAGRAPH:
  "[DECK NAME] is a 33-card gentle oracle deck created for those who are navigating
  the tender territory of [HEALING TOPIC]. Each card is a soft whisper of validation
  — a reminder that you are not broken, that your feelings make sense, and that
  healing does not mean erasing what happened. It means befriending yourself
  with honesty and grace."

SECTION: "HOW TO USE YOUR DECK" (soft title)
  5 gentle steps:
  1. Find a quiet moment — Light a candle, make tea, or simply sit where you feel safe.
  2. Breathe first — Take three slow breaths before touching your cards. Let each exhale say "I am here now."
  3. Draw with intention — Hold a soft question. Not a demand. Something like "What does my heart need today?"
  4. Receive without forcing — Read the card. Notice what stirs. Trust whatever comes.
  5. Carry it tenderly — Keep the card near you. Let its message settle slowly, like morning light.

SECTION: "A GENTLE REMINDER" (callout box, warm border)
  "This is not a deck of answers — it is a deck of companions. Some cards
  will feel like a warm hand on your shoulder. Others might stir discomfort.
  Both are welcome here. You are not doing it wrong. There is no wrong draw,
  no wrong feeling, no timeline. You are safe to feel whatever arises."

FOOTER: page_footer(d, 1, "Welcome")
```

## Template: Gentle Ritual Companion (2-3 pages)

```
HEADER: page_header(img, d, "Gentle Ritual Companion", "Sacred practices to accompany your healing")

SECTION: "THE GENTLE MORNING CHECK-IN"
  Time: 3-5 minutes
  Materials: A single card from this deck, your journal, a candle (optional)
  
  Each morning, draw one card and place it where you can see it. Read the
  card's message slowly — twice if you wish. Then ask yourself softly:
  • What feels true about this message for me today?
  • Where in my body do I feel this card's energy?
  • What small kindness can I offer myself right now?
  
  Write anything that arises in your journal. There is no wrong answer.

SECTION: "THE COMPASSIONATE EVENING REVIEW"
  Time: 5-10 minutes
  Materials: Journal, today's card
  
  As the day closes, return to your card. Reflect:
  • How did today's card speak through my experiences?
  • What moment today asked me to be gentle with myself?
  • What am I ready to release before sleep?
  
  End with three slow breaths and a whisper: "I did enough today. I am enough."

SECTION: "RITUAL FOR DEEPER HEALING (WHEN READY)"
  ⚠️ Only do this when you feel ready and resourced.
  
  Choose a card that stirs something tender in you. Place it before you.
  Light a candle. Take five slow breaths.
  
  Gently place your hand over your heart and say:
  "I am safe. I am here. Whatever comes, I can be with it."
  
  Read the card aloud. Notice which words land softly and which ones
  create a flutter. Neither is wrong. Breathe into the flutter.

  Close with: "Thank you for showing me what needs my care."

FOOTER: page_footer(d, 1, "Ritual Companion")
```

## Template: 30-Day Journal (one prompt per page × 30 days)

```
Each day follows this structure:

DAY [N]
"Soft prompt title that matches the day's theme"

GENTLE INVITATION:
"A warm, open-ended invitation for the day's reflection..."

SOFT PROMPTS (choose one or more, only if they feel right):
• Prompt 1 — "What would it feel like to..."
• Prompt 2 — "If your [inner child / wounded self / heart] could say one thing..."
• Prompt 3 — "Where do you notice softness in your body right now?"

TODAY'S AFFIRMATION:
"I am allowed to move at my own pace. Healing is not a race — it is a return to myself."

A SMALL GENTLE PRACTICE (optional):
• Today I will offer myself [one small kindness]
• Today I will notice [one gentle truth]
• Today I will honour [one part of my journey]
```

## Template: Closing Blessing (1 page)

```
HEADER: page_header(img, d, "Closing Blessing", "A tender farewell from [DECK NAME]")

BLESSING TEXT (centred, warm, poetic):
  "And so the cards return to their resting place,
  but the seeds they planted remain in your heart.
  
  You have shown up for yourself.
  You have read words that stirred the tender places.
  You have breathed through the moments that asked for courage.
  
  This is not the end of your healing —
  it is a beautiful milestone on a path that is yours alone.
  
  Keep the cards close. Return to them whenever you need
  a gentle hand on your shoulder, a soft voice that says
  'You are not alone. You are not too much. You are on your way.'
  
  With tenderness and trust,
  Roacle"

THANK YOU SECTION:
  "Thank you for trusting this deck with your inner world.
  If these cards supported your journey, please consider leaving
  a review — your words help other gentle souls find their way here too.
  
  With deep gratitude,
  [Your Name / Roacle]"

FOOTER: page_footer(d, 1, "Closing Blessing")
```

## Template: Etsy Listing

```
TITLE (max 140 chars):
[DECK NAME] — 33 Gentle Oracle Cards | Digital Printable | [HEALING TOPIC] Healing | Trauma-Informed | Self-Compassion Cards | PDF Download

DESCRIPTION (emoji formatted):

✦ WELCOME, GENTLE SOUL ✦

[DECK NAME] is a tender, trauma-informed 33-card oracle deck for those navigating the tender territory of [HEALING TOPIC]. Created with deep reverence for your unique healing journey.

✦ WHAT'S INCLUDED ✦

🌸  33 gently illustrated cards (digital PDF)
🌸  Welcome & Guidebook PDF
🌸  Gentle Ritual Companion PDF  
🌸  30-Day Gentle Recovery Journal PDF
🌸  Closing Blessing & Thank You PDF
🌸  Etsy Listing (this file)

✦ FOR YOU IF... ✦
• You are navigating [HEALING TOPIC]
• You prefer gentle, trauma-informed language
• You want a companion, not a fix
• You believe healing is a return to self, not an erasure

✦ THIS IS A DIGITAL DOWNLOAD ✦
No physical product will be shipped. Instant download after purchase. For personal use only.

✦ A GENTLE DISCLAIMER ✦
This deck is a self-reflection tool and does not replace professional therapeutic support. If you are in crisis, please reach out to a qualified professional or crisis line. You deserve support.

TAGS (13 tags, ≤20 chars each):
oracle cards, printable oracle, gentle healing, trauma informed, [TOPIC] healing, self compassion, digital oracle, printable deck, healing journey, inner child, spiritual wellness, affirmation cards, journal prompts

PRICE: $8.99
```

## Trauma-Informed Language Bank (Roacle Voice)

### Words to use:
- Gentle, softly, tenderly, warmly
- At your own pace, whenever you feel ready
- Honouring your journey, with compassion
- You are safe here, there is no wrong way
- Notice what stirs, without forcing
- Breathe into it, let it rest
- Offer yourself, allow yourself, invite yourself
- Your feelings make sense, you are not broken
- Both/and, not either/or

### Words to avoid:
- MUST, SHOULD, ALWAYS, NEVER (authoritative)
- Power through, force, push through
- Conquer, overcome, defeat (combat language)
- Fix, correct, problem (pathologizing)
- You need to, you have to, it's time to
- Toxic, broken, damaged
- Simply, just, only (minimizing)
