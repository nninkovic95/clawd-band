# Sticker port: where it stands
- Pipeline: gen/conv.py (converter), gen/stickers.py (list, numbers, per-sticker options), gen/load.py.
- ./build.sh regenerates cand/hooks/sprite/stickers.ts and docs/preview/drafts/stickers.html (repo), plus st.png.
- python3 -I cmp.py out.png N N ...  shows original frames at our 400 ms times over our frames.
- Options per sticker: text=[source rows to drop], top=[4 source rows for our rows 0-3], colors={rgb: key},
  clean (rebuild turned frames from nearest upright frame), tolerance (off-grid edge count), messy/keep frame lists, post=[fn(g, i)].
- Still to do: hand props where the original's prop is too tall for 4 rows (sleep cap+z, fish hearts, thinking glyphs,
  duck bubble, proceed box, deadline timer bar, blame/todo/rmrf/clear/bye mini screens, deploy smoke, compact press, lgtm stamp,
  banned hammer/sign, limit battery, offwork clock), clone mini Clawds, error turned frames 5 and 8, passed jump frames.

## User decision (latest)
Reserve, pose not decided yet: #35 error, #34 notfound, #32 offwork, #29 bye, #26 lgtm, #23 compact (remove the "/compact" text
from the press), #22 subagents, #19 clone (meant for orchestrating), #18 loop, #15 rmrf, #8 proceed, #6 ultrathink (remove the light bulb), #30 esc (the button must not say "esc": no letters on it).
Next step: give stickers.py a 'reserve' flag; keep reserve stickers out of POSES/BY_POSE but still on the review page
(their own "reserve" section, numbers unchanged), then go on with the fixes for the rest.

## Done (session 3)
- Reserve split: conv.py writes BY_POSE (plugin, 27 stickers) and ALL_BY_POSE (page only, 40). cand/hooks/sprite-preview.ts
  imports ALL_BY_POSE for the page; cand/hooks/sprite.ts imports BY_POSE. Page has "In use" and "Reserve" sections.
- Hand fixes as post functions in gen/stickers.py: #6 no_bulb, #23 no_press_text, #30 blank_key; #2 sleep_cap, #3 fish_hearts,
  #5 think_glyphs, #7 duck_bubble, #10 deadline_bar, #12 blame_screen, #13 todo_screen, #17 deploy_fuses, #24 clear_screen,
  #25 passed_check, #31 battery, #33 banned_sign. Helpers: put, stamp, clear_top, screen, stand (plain Clawd).
- Waiting for the user's verdict on the page.
