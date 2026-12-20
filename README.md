# AccessGap — find where the signing stopped

Emergency broadcasts lose their signer all the time: cropped out, covered by
a graphic, dropped in a rebroadcast. The audio still sounds complete, so the
hearing team that produced it never notices. AccessGap lines up **what was
said** against **what was signed** and flags the exact seconds where speech
continued and signing did not.

## The sample, honestly

No real person and no faked transcript. The flood-warning signer was
generated with Sign-Speak `slg.3.md`, the voice with `tts.1`, then the signer
was removed for 10.5–18s to simulate a rebroadcast camera cut. The result was
analysed with `asr.1` + `iris.5.gaze`:

- Speech, 0:11.1–0:14.5: *"Move to higher ground now do not drive through
  water on the road"*
- Signing in that window: **none recognised.** IRIS read the segments before
  and after almost verbatim (91% confidence), errors included — "town hall"
  where the script said "community hall".

The one instruction that mattered most is the one Deaf viewers never got.
AccessGap turns that into a timestamp, a sentence, and a review ticket.

## How it works

`POST /v1/audio/transcriptions` and `POST /v1/sign/translations` on the same
video, then segment alignment with a 3-second grace on both sides, because
interpreters lag speakers by design. A speech segment with under 35% signing
nearby is flagged. **A flag is a review cue for a human, never a grade of an
interpreter** — recognition can miss signing too.

- `app/` — web app (sample, timeline, review queue, analyse your own https
  video server-side; the API key never reaches the browser)
- `accessgap/gaps.py` — the alignment core, 12 tests

One rule, two views — so the code and the site cannot drift apart:
`segment_flags()` in `gaps.py` is the deployed UI rule from
`app/public/index.html` `analyse()` (speech segment ≥2s, signing expanded
by 3s grace both sides, flagged under 35% covered), and it is tested,
including the 35% boundary and the sample shape. `uncovered()` is a
supplementary interval diagnostic (uncovered speech ≥3s) for long
continuous speech; it is not what the UI flags. On the real sample both
point at the same 11.152–14.510s sentence.

## Run it yourself

Live: https://accessgap.vercel.app/ — no login, sample included.

Tests (Python 3.9+, standard library only, no install):

```sh
python3 -m unittest discover -s accessgap/tests -v   # 12 tests
```

Sample site locally. Note `broadcast.mp4` is **not** in the repo as a
binary: it is stored as `app/broadcast.b64` and decoded by the Vercel
build (`app/vercel.json`). Decode it once, then serve the static app:

```sh
base64 -d app/broadcast.b64 > app/public/broadcast.mp4
python3 -m http.server 8000 -d app/public
# open http://localhost:8000 — sample, timeline and review queue work offline
```

The "analyse your own video" form needs the serverless function in
`app/api/analyze.js`, so a plain static server will not run it. Deploy
`app/` as the root directory on Vercel (framework preset: Other) with one
environment variable, or run the same layout with `vercel dev` from `app/`:

```sh
# in the Vercel project settings, or app/.env.local for vercel dev:
SIGN_SPEAK_API_KEY=<your Sign-Speak key>   # server-side only, never in the browser
```

No other keys, database, or build step. The function accepts a direct
https `.mp4/.mov/.webm/.m4v` URL, calls `asr.1` + `iris.5.gaze`, polls both
jobs, and returns the two transcripts; alignment happens in the browser.

`tools/` and `video/` are provenance, not the reproduction path: the
one-off scripts that generated the sample (they read a local `SSK`
environment variable) and built the demo video, with local paths. You do
not need them to run, test, or deploy AccessGap. `app/public/sample.json`
is the real, unedited Sign-Speak output behind the sample.

## Limits

One signer in frame, ASL today, false flags go to a human by design, and a
signer who is present but tiny may read as absent — arguably the right answer
for a viewer too. Only analyse video you have the right to analyse, with the
consent of the people signing in it.

AI tools helped build this. Ijo Lumut, Indonesia. IRIS 5 Hackathon.
