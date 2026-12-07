# What to expect

Recognition is not instant: the provider needs to hear a piece of each track first. Measured on
a real turntable (November 2026, version 0.9, about 20 sides of 9 records, AudD speed correction
set for that turntable; updated for 0.13 with test sessions of December 2026, with the automatic
speed calibration):

| Situation | Title appears after | AudD requests |
|---|---|---|
| **A track you have never played** (identified by AudD) | usually **24–33 seconds**; on some records 1–2.5 minutes (e.g. a new double LP, two sides: 5 of 7 new tracks after 24 s, 2 after about a minute) | usually 1; on some records 2–5 |
| **A track you have played before** (recognized locally) | often **4–8 seconds**, usually within **20 seconds** (e.g. 100 minutes of one LP, four sides: every track after 4–19 s, no AudD request; another LP, two sides of about 20 tracks: all after 4–19 s, 1 request) | 0 |
| **The needle dropped in the middle of a known track** | 8–25 seconds; the position in the song up to about 10 seconds later | 0 (once 1, when the position stays uncertain; up to 5 when AudD misses it) |
| **A track AudD doesn't identify** | not shown; the provider keeps trying sparingly | up to 20 per track |

**Honest notes:** AudD knows some recordings only in parts (in one test only 2 of 11 stretches of
a song were found), and how fast it answers differs per record: one LP was found at the first try
for every track, another needed 3–4 tries per track. A track AudD never identifies is never
learned, so it won't be recognized locally either. An unstable connection between the turntable
input and Music Assistant (audio dropouts) costs recognitions too.

Why it takes this long:
- The first local looks happen after **4 and 8 seconds** of a track (on what has been heard so
  far), then after 12 seconds and every 6 seconds after that.
- AudD often doesn't recognize the first part of a track (the intro), so the provider waits
  until ~24 seconds before asking AudD, and tries again later if needed.
- On vinyl, every play sounds slightly different, so local recognition collects evidence over a
  few lookups before it is sure (only evidence that lines up in time with an earlier play
  counts). This avoids showing a wrong title.

So: **the first time you play a record, expect about half a minute per track before the title
shows (usually one AudD request). The next times tracks are recognized locally, often within
4 to 8 seconds and usually within 20, for free.**

## Tips for the best results

What we learned from many test sessions on a real turntable:

- **Play a side from the start the first time.** The provider learns each track while it plays,
  and AudD's answer tells it where in the song it is. A track first heard from its beginning gets
  learned completely, with the right start and length.
- **Let tracks play to the end.** What you skip is not learned, so a later play from that point
  needs AudD again. At the end of a track (the silence, or the next track starting) the provider
  also measures the track's real length on your record, which can differ from AudD's.
- **Play a record twice if you can.** The second play is usually recognized locally and stores
  a second set of fingerprints (two plays per track are kept), which makes later recognition more
  reliable. On records without silence between tracks it also measures each track's length a
  second time; a length measured twice replaces AudD's, so track changes are detected at the right
  moment.
- **Keep *Faster recognition at the start of known tracks* on.** In our tests about 50 % more tracks
  were recognized locally with it, with fewer AudD requests, for about 25 % more disk space.
- **Give your turntable's audio a stable connection to Music Assistant.** When the stream drops
  out (e.g. a weak Wi-Fi link to the device with the line-in), short dropouts are ignored, but a
  dropout of 10 seconds or more looks like the end of the track: the rest is treated as a new
  track and may cost an extra AudD request. A wired connection or a good Wi-Fi signal helps.
- **The first record on a new installation may take a few minutes per title** while the provider
  calibrates the speed AudD needs for your turntable (from 0.12, automatic). If AudD keeps missing
  many tracks after that, check your turntable's speed (see [Questions](faq.md)). Local
  recognition does not need it.
- **Dropping the needle in the middle of a track is fine** once the track has been learned: it
  is recognized locally, usually within 20–30 seconds, and the position in the song follows a
  little later.

[Back to the README](../README.md)
