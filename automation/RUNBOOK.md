# Gold Souk daily posting runbook

Contact: info@goldsouk.com. The owner has given standing approval to publish without review (6 Dec 2026). Never name the owner anywhere public.

## Website rules (set by the owner, 6 December 2026; these override anything below)
- One currency on goldsouk.com: US dollars, written with a plain "$" sign (never "US$", never "USD 1,234"). No dirham figures on the website; visitors switch currency themselves and the choice follows them across the site.
- Daily Gold Report figures (automation/reports/<date>.json) are in dollars: e.g. ["Spot gold", "$3,795 an ounce"], ["24 karat", "$121.89 a gram"], ["22 karat", "$111.77 a gram"]. No AED lines.
- Never assume where a reader is: no UAE VAT on website figures. Times on the website in UTC, never "Dubai time".
- Outside links and sources go in the page footer only (the report's "sources" list), never as links in the body text.
- automation/site/sitewide.py enforces these on every build. Never remove it or undo its changes.

Accounts (vidIQ, check with vidiq_social_account_list):
- Instagram goldsouk.official 29489059820750457
- TikTok Goldsouk.official _000v4mQVley6goXXDClJ0DkStBJVmpXvgTR (PUBLIC_TO_EVERYONE, comments on, music confirmed)
- X @_GoldSouk 2129583309436878848 (5 credits per post, 40 with a link; only post when credits allow, never with a link)
- Facebook: not connected yet.

Each day, for the date's three rows in calendar.json (08:00, 13:00, 19:00 Dubai = UTC+4):
1. Price rows: get today's gold spot in USD/oz from a reliable source (web search), AED = USD x 3.6725, per gram = /31.1035, karat factors 24K .999, 22K .916, 21K .875, 18K .75. Fill {24K} {22K} {21K} {18K} {AG} {PT} {date}. Skip a figure you cannot source; never guess.
2. Rows marked "Check figures": verify the fact with a web search first; if it cannot be confirmed, swap in an unflagged evergreen row and note it.
3. Render: node make_post.js out/<slot> ... then make_video.sh out/<slot> out/<slot>.mp4. Every video carries assets/music.wav (all videos must have background music).
4. Commit the mp4s to public/social/<date>/ and push; wait about 2 minutes for Cloudflare to deploy, then upload with vidiq_video_upload using https://goldsouk.com/social/<date>/<file>.mp4.
5. Draft with vidiq_social_post_draft_create (Instagram + TikTok, publishAt at the slot time), then vidiq_social_post_publish.
6. Brand: British spelling, no emoji, no exclamation marks, numbers with date and source, never sell, never call a dealer verified unless it passed Gold Souk Verified checks.
