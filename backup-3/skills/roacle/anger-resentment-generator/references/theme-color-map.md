# Theme Color Map for v5 Anger-Design Decks

Jedes Deck braucht thematisch passende Farben. Die v5 Generator-Farben sind 
hartcodiert als `C = {...}` Dict. Dieses Mapping wird von `batch_v5_builder.py`
verwendet (Funktion `get_deck_colors()`).

## Farbschema-Struktur
```python
C = {
    "bg": "#F5F0E6",        # Hintergrund hell
    "bg2": "#F2EBE3",       # Hintergrund alternativ
    "text": "#2E1E18",      # Text (Überschriften)
    "body": "#3b2e28",      # Text (Fließtext)
    "mid": "#5A4840",       # Mittelton
    "light": "#7a6258",     # Hellton (Accent)
    "red": "#A84848",       # Primärakzent (rot/gold im Anger-Design)
    "gold": "#C4A24A",      # Gold-Akzent
    "tan": "#C8B49A",       # Tan/Beige
    "closing_red": "#7a2e1e", # Dunkelrot für Closing-Seiten
}
```

## Vollständige Farb-Map (26 Schemata)

### Abandonment Wound / Relationship Patterns
```python
{"bg":"#F5F0E6","bg2":"#F2EBE3","text":"#2E1E18","body":"#3b2e28","mid":"#5A4840","light":"#7a6258","red":"#C47B8C","gold":"#D4A574","tan":"#C8B49A","closing_red":"#9B5A6B"}
```

### Generational Healing / Cycle Breaker
```python
{"bg":"#F0F5EB","bg2":"#EBF0E5","text":"#1E2E18","body":"#283828","mid":"#4A5A40","light":"#6A7A5A","red":"#5A8B4A","gold":"#B8963E","tan":"#A8B49A","closing_red":"#3A6B2E"}
```

### Divine Feminine
```python
{"bg":"#F5F0F2","bg2":"#F0EBED","text":"#2E1828","body":"#3B2835","mid":"#5A4058","light":"#7A6078","red":"#C48BA8","gold":"#D4A574","tan":"#C8B49A","closing_red":"#9B5A7B"}
```

### Father Wound Healing
```python
{"bg":"#F0EDE8","bg2":"#EBE8E3","text":"#1E2018","body":"#2E3028","mid":"#4A5040","light":"#6B6B58","red":"#8B6B4F","gold":"#C4A24A","tan":"#B8A88A","closing_red":"#6B4A2E"}
```

### Forgiveness
```python
{"bg":"#F5F0E6","bg2":"#F0EBE0","text":"#2E2818","body":"#3B3528","mid":"#5A5040","light":"#7A7058","red":"#D4A574","gold":"#C4A24A","tan":"#C8B49A","closing_red":"#A87B3C"}
```

### Inner Child Healing (Gentle)
```python
{"bg":"#F5F2EE","bg2":"#F0EDE8","text":"#2E2018","body":"#3B3028","mid":"#5A5048","light":"#7A6A60","red":"#E07A5F","gold":"#D4A574","tan":"#D4C4B0","closing_red":"#B8604A"}
```

### Inner Critic / Self-Judgment
```python
{"bg":"#F0EEF5","bg2":"#EBE8F0","text":"#1E182E","body":"#2E283B","mid":"#4A405A","light":"#6A607A","red":"#9B8EC4","gold":"#C4A24A","tan":"#B4A8C4","closing_red":"#7B6E9B"}
```

### Inner Peace & Stillness
```python
{"bg":"#EEF2F5","bg2":"#E8EDF0","text":"#181E2E","body":"#282E3B","mid":"#404E5A","light":"#606E7A","red":"#8FBCB4","gold":"#C4A24A","tan":"#A8B4BC","closing_red":"#6B8B8B"}
```

### Intuition & Inner Knowing (Inner Wisdom)
```python
{"bg":"#F5F2EC","bg2":"#F0EDE6","text":"#1E1E2E","body":"#2E2E3B","mid":"#4A4A5A","light":"#6A6A7A","red":"#C4A44A","gold":"#D4B44A","tan":"#C4B49A","closing_red":"#9B8B3A"}
```

### Letting Go & Surrender
```python
{"bg":"#F2F0EC","bg2":"#EDEBE6","text":"#2E2818","body":"#3B3528","mid":"#5A5040","light":"#7A6A5A","red":"#C4B49A","gold":"#C4A24A","tan":"#C8B49A","closing_red":"#9B8B6B"}
```

### Money Wound
```python
{"bg":"#F0F0E8","bg2":"#EBEBE2","text":"#1E2E18","body":"#2E3B28","mid":"#4A5A40","light":"#6A7A5A","red":"#A87B3C","gold":"#D4A44A","tan":"#B4A880","closing_red":"#7B5A2E"}
```

### Mother Wound Healing
```python
{"bg":"#F5EEF0","bg2":"#F0E8EB","text":"#2E181E","body":"#3B282E","mid":"#5A404A","light":"#7A606A","red":"#D4A0A0","gold":"#D4A574","tan":"#C8B0B0","closing_red":"#B47A7A"}
```

### Nature & Grounding
```python
{"bg":"#EEF5EC","bg2":"#E8F0E5","text":"#182E18","body":"#283B28","mid":"#405A40","light":"#607A5A","red":"#5A7B4A","gold":"#B8963E","tan":"#A8B49A","closing_red":"#3A5B2E"}
```

### Perfectionism
```python
{"bg":"#F5F0EE","bg2":"#F0EBE8","text":"#2E1818","body":"#3B2828","mid":"#5A4040","light":"#7A6060","red":"#C48B8B","gold":"#C4A24A","tan":"#C4B0A8","closing_red":"#9B6B6B"}
```

### Sacred Masculine
```python
{"bg":"#EDEDF0","bg2":"#E8E8EB","text":"#1E1E2E","body":"#2E2E3B","mid":"#4A4A5A","light":"#6A6A7A","red":"#4A6B8B","gold":"#C4A24A","tan":"#A8A8B4","closing_red":"#2E4A6B"}
```

### Rest & Stillness (Sacred Rest)
```python
{"bg":"#ECEEF5","bg2":"#E6E8F0","text":"#181E2E","body":"#282E3B","mid":"#404E5A","light":"#5A6E7A","red":"#5A6B8B","gold":"#C4A24A","tan":"#A0A8BC","closing_red":"#3A4A6B"}
```

### Self-Compassion
```python
{"bg":"#F5F0F0","bg2":"#F0EBEB","text":"#2E1818","body":"#3B2828","mid":"#5A4040","light":"#7A6060","red":"#E8B4B4","gold":"#D4A574","tan":"#D4C0C0","closing_red":"#C48B8B"}
```

### Shadow Work (Shadow Self)
```python
{"bg":"#EDEAF0","bg2":"#E8E4EB","text":"#1E182E","body":"#2E283B","mid":"#4A405A","light":"#5A4A6B","red":"#6B4A8B","gold":"#C4A24A","tan":"#A898B4","closing_red":"#4A2E6B"}
```

### Shame & Guilt
```python
{"bg":"#EEF0F5","bg2":"#E8EBF0","text":"#181E2E","body":"#282E3B","mid":"#404E5A","light":"#5A6E7A","red":"#8B9EC4","gold":"#C4A24A","tan":"#A0A8BC","closing_red":"#6B7E9B"}
```

### Sleep & Dreams
```python
{"bg":"#E8EAF0","bg2":"#E2E5EB","text":"#18182E","body":"#28283B","mid":"#3A4A5A","light":"#4A5A6B","red":"#3A4A6B","gold":"#C4A24A","tan":"#8B9BA8","closing_red":"#2E3A5A"}
```

### Life Purpose (Soul Purpose)
```python
{"bg":"#F5F0E8","bg2":"#F0EBE2","text":"#2E2818","body":"#3B3528","mid":"#5A5040","light":"#7A7058","red":"#C4A44A","gold":"#D4B44A","tan":"#C4B49A","closing_red":"#9B8B3A"}
```

### Transformation & Growth
```python
{"bg":"#F5ECE8","bg2":"#F0E6E2","text":"#2E1818","body":"#3B2828","mid":"#5A4038","light":"#7A6058","red":"#C47B3A","gold":"#D4A44A","tan":"#C4A888","closing_red":"#9B5A2E"}
```

### Trust & Betrayal
```python
{"bg":"#F2F0EC","bg2":"#EDEBE6","text":"#1E2018","body":"#2E3028","mid":"#4A4A40","light":"#6B6A5A","red":"#D4A08B","gold":"#C4A24A","tan":"#B8A898","closing_red":"#A87B6B"}
```

### Anger & Transformation (Golden Thorn)
```python
{"bg":"#F5EDE8","bg2":"#F0E8E2","text":"#2E1818","body":"#3B2820","mid":"#5A4038","light":"#7A5848","red":"#A84848","gold":"#C4A24A","tan":"#C4A898","closing_red":"#7A2E1E"}
```

### Light & Shadow (Lumina Veil)
```python
{"bg":"#F0EEF2","bg2":"#EBE8ED","text":"#1E182E","body":"#2E283B","mid":"#4A405A","light":"#6A607A","red":"#8B7B9B","gold":"#C4A24A","tan":"#A89BC4","closing_red":"#6B5B8B"}
```

### Animal Spirit Guides (Wildheart)
```python
{"bg":"#EEF2EC","bg2":"#E8EDE5","text":"#182818","body":"#283828","mid":"#405840","light":"#5A7A5A","red":"#5A7B4A","gold":"#C4A24A","tan":"#98B48A","closing_red":"#3A5B2E"}
```

### Sacred Body Practice (Mudra)
```python
{"bg":"#F0EDF2","bg2":"#EBE8ED","text":"#1E182E","body":"#2E283B","mid":"#4A405A","light":"#6A4A6B","red":"#6B4A8B","gold":"#C4A24A","tan":"#9B8BA8","closing_red":"#4A2E6B"}
```
