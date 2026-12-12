# Posting instructions for a browser agent (used by the `webhook` backend)

You receive `video`, `cover`, `caption`, `hook` and `handle`. Post the reel on instagram.com:

1. Make sure you are signed in as the channel handle. Accept "Save your login info".
2. Duplicate check: open the profile's Reels tab. If a reel with the same hook is already there,
   do not post again; report it as posted with its URL and the note "already on profile".
3. Create → Post → select the video. Choose Reel if asked. Crop: ORIGINAL / 9:16, never 1:1 or 4:5.
   No filters, trims or music.
4. Upload the cover if the cover step allows it. Paste the caption exactly, with every line break.
5. Share once and wait for the confirmation. Open the new reel and copy its URL.
6. Do not like, follow, comment or DM.

Answer with JSON: {"posted": true|false, "url": "<reel url or null>", "note": "<short>"}
