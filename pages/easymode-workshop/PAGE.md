# סדנת "איך להיות מעושר"

- Live: https://easymode-workshop.netlify.app (Netlify site `easymode-workshop`, id 83642980-7e78-46b2-9a79-9487addbfe9c)
- Preview artifact: https://claude.ai/artifact/FvWJPv14u8gVTdpoaDGoq6 (slug 78d86af2-9486-47fd-b23a-c1068b5d0315)
- Payment: https://pay.sumit.co.il/4gndnw/18s3r4l/ → after purchase redirects to Niv's Google Form questionnaire
- Event: Friday 25.12.26, 9:00, My Campus, HaLehi 21, Bnei Brak. ₪120 single / ₪190 couple. 30 seats.
- Copy source: Google Doc 1TlQOki0-HF3rwXb8LEmnvaHl5no2MqCqT_NKkdd4zIE. Photos: Drive folder 1KaOsFKuLHwIONJGfMIlCRNseiStLLJvx

See AUTOMATION.md for payments, Make, Rav Messer, message drafts and accounts.

## Open items (Dec 5, 2026)
- Invitation video (16:9) not filmed yet: replace the img in `#video` (hero-media).
- No end time, parking or cancellation policy on the page by Niv's choice; add a cancellation policy before paid ads.
- Niv to confirm: test purchase reaches the questionnaire; Suez One shows on the live site; Netlify icon gone.

## Sold out (17.12.26)
- Page shows bright-red SOLD OUT; payment buttons, prices and sticky bar removed.
- Waitlist: Tally form https://tally.so/r/o9B0eN (edit: https://tally.so/forms/o9B0eN/edit). Niv connects Google Sheets in Tally's Integrations tab (nivisraeli20).
- Waitlist sheet (Tally → Sheets, nivisraeli20): https://docs.google.com/spreadsheets/d/1ds0mGMO73R87qq4cnG4uA81WMMi4jQZKvTlUYoYpOCI/edit — tested 17.12, row arrives.
- Sumit and Grow payment pages must be closed by Niv.

## YouTube source tracking (20.12.26) – LIVE (deploy 6b28058a, Tally published)
- Page script saves utm_source/medium/campaign/content on first visit (localStorage, 60 days; a new UTM link overrides) and appends them to every Tally button. No UTM but referrer youtube.com → utm_source=youtube (video unknown).
- Tally o9B0eN: hidden fields utm_source, utm_medium, utm_campaign, utm_content, ref (ref unused) added; form published 20.12.
- Short link per video: https://easymode-workshop.netlify.app/yt/<video-slug> (site/_redirects, 302 to the full UTM link). Long form still works.
- After going live: test submission, check the new columns reach the waitlist sheet (Tally docs don't say if new fields add columns automatically); delete the test row.
- Verified 29.12: /yt/easymode-1 → 302 to UTM link (curl). Waitlist sheet now has columns utm_source…ref (D–H). 7 sign-ups 21–28.12, all utm_source=ig / link_in_bio (Instagram adds these itself). 0 from YouTube so far. Niv's two phone tests on 20.12 never arrived (cause unknown).
- Environment now allows tally.so, api.tally.so, easymode-workshop.netlify.app (live checks possible from the sandbox).
