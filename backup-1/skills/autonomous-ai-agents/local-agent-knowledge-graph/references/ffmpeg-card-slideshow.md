# ffmpeg Card Slideshow Video

Create a 10-second (or custom-duration) slideshow video from card images in a Cards/ folder.

## When to Use
- Scott has a folder of card images (JPGs, ~29 per deck) and wants a quick preview video
- Works with images from `data/` (roacle-kopie) or `material/card-assets/`
- 100% local, 0 tokens, 0 cloud — pure ffmpeg

## The Numbers

| Deck Size | Duration | Per-Image |
|-----------|----------|-----------|
| 29 cards  | 10 sec   | 0.345 sec |
| 29 cards  | 15 sec   | 0.517 sec |
| 52 cards  | 10 sec   | 0.192 sec |
| 38 cards  | 10 sec   | 0.263 sec |

Formula: `per_image = total_seconds / image_count`

## Command Template

```bash
CARDS_DIR="/d/path/to/Deck/Cards/"
OUT_DIR="/d/path/to/Deck/"
SECONDS=10

cd "$CARDS_DIR"

# Count images
IMG_COUNT=$(ls -1v *.jpg | wc -l)
PER_IMAGE=$(echo "scale=4; $SECONDS / $IMG_COUNT" | bc)

# Build concat file list with absolute paths
ls -1v *.jpg | while read f; do
  echo "file '$(pwd -W)/$f'"
  echo "duration $PER_IMAGE"
done > /tmp/slideshow_imgs.txt

# Render video
ffmpeg -y -f concat -safe 0 -i /tmp/slideshow_imgs.txt \
  -c:v libx264 -pix_fmt yuv420p -preset medium \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,\
       pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30" \
  "$OUT_DIR/deckname_${SECONDS}s.mp4" 2>&1 | tail -5
```

## File Naming Convention
- Input: `Cards/*.jpg` (sorted alphabetically by ls -1v)
- Output: `DeckName/deckname_Ns.mp4` (e.g. `nervous_system_reset_10s.mp4`)

## Notes
- Windows ffmpeg does NOT support `-pattern_type glob` — MUST use concat demuxer with file list
- Always use `$(pwd -W)` for absolute Windows paths in the file list (MSYS path translation)
- The concat demuxer needs `file '/absolute/path/to/image.jpg'` + `duration 0.3448` per image
- Add the last image WITHOUT a duration line (concat uses it as implicit end)
- Output is ~2.7 MB for 29 cards at 10 seconds, Full HD
- The `scale` + `pad` filter handles portrait card images (784×1168) fitting into 16:9 landscape
