#!/bin/bash
# regenerate stickers.ts, render the page and a PNG of it
set -e
S=/var/tmp/claude-1000/stickers
cd $S/gen && python3 -I conv.py ../cand/hooks/sprite >/dev/null && cp ../cand/hooks/sprite/stickers.json .
cd /home/slept/dev/clawd-band && ONLY=${ONLY:-} TITLE="the 40 stickers, ported frame by frame" node $S/render-stickers.ts $S/cand/hooks/sprite-preview.ts docs/preview/drafts/stickers.html 2>/dev/null
python3 -I $S/peek.py docs/preview/drafts/stickers.html $S/st.png
