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
- `accessgap/gaps.py` — the alignment core, 9 tests:
  `python3 -m unittest discover -s accessgap/tests`

## Limits

One signer in frame, ASL today, false flags go to a human by design, and a
signer who is present but tiny may read as absent — arguably the right answer
for a viewer too. Only analyse video you have the right to analyse, with the
consent of the people signing in it.

AI tools helped build this. Ijo Lumut, Indonesia. IRIS 5 Hackathon.
