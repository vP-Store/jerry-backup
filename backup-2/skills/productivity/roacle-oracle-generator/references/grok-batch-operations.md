# Rick's Grok Image Generation — Operational Data

## Correct Command (HEADLESS, no browser)

```
grok -m grok-composer-2.5-fast -p "your prompt here" --output-format json
```

**The `--output-format json` flag is NOT optional.** Without it on Windows, Grok opens the interactive TUI/browser and hangs indefinitely. With this flag, it runs headlessly and returns JSON with the image saved to a session cache folder.

## Finding the Output

Grok saves images to: `~/.grok/sessions/<session-id>/images/`
After each generation, find the newest .jpg/.png file and copy to the target.

## Timing Per Card (measured 2026-06-02)

| Step | Duration |
|------|----------|
| Grok generation (first card) | ~80-120s |
| Grok generation (subsequent cards) | ~60-100s |
| Mandatory wait between cards | 60s |
| **Total per card** | **~2-3 min** |

## Batch Sizing for delegate_task (600s timeout)

| Batch Size | Est. Duration | Fits 600s? | Tested? |
|------------|--------------|------------|---------|
| 2 cards | ~5-6 min | ✅ Yes | No |
| 3 cards | ~7-8 min | ✅ Yes | ✅ Yes (passed) |
| 4 cards | ~10-12 min | ⚠️ Risky | No |
| 5 cards | ~13-15 min | ❌ No | ❌ Timeout |

**Safe rule: max 3 cards per delegation.** For 28 cards: 9 batches of 3 + 1 batch of 1 = 10 delegations.

## Path Pitfall

Subagents consistently save to the wrong folder if the path isn't ABSOLUTE:
- Correct: `C:\Users\kevin\Desktop\Rick Sanchez\Jerry\images\card_01.png`
- Wrong: `C:\Users\kevin\images\card_01.png` (subagent's cwd)

**Fix:** Always specify the COMPLETE absolute path in the delegation goal. Verify the output path in every batch by checking with `ls -la`.

## Prompt Template

```
Pastel feminine watercolor oracle card, NOT photorealistic.
Soft flowing watercolors, gentle pastel pinks and lavenders,
warm golden light, dreamy and tender atmosphere.

TEXT ON CARD clearly visible — title large, then affirmation,
then 4 numbered prompts:

Card N — Title
Affirmation: ...

Prompts:
1. ...
2. ...
3. ...
4. ...
```

## Error Recovery

If a batch fails mid-way:
1. Check `images/` folder for what was generated (ls -la by timestamp)
2. Continue from the next card number in a new delegation
3. If multiple batches fail: reduce batch size to 2 cards

If Grok opens a browser: the `--output-format json` flag was omitted. Cancel, add the flag, retry.
