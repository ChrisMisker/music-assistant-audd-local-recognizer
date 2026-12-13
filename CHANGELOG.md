# Changelog

## 0.13.1 (2026-12-13)

The last release of Audio Recognizer: it is replaced by
[Vinyl Recognizer](https://github.com/ChrisMisker/music-assistant-vinyl-recognizer), which does
everything this provider does, and more: free with Shazam (an unofficial API) or with AudD as
before, your Discogs collection for the names and cover of your own pressing and the next track the
moment it starts, and a page in Music Assistant with what you played.

- **What to do:** install Vinyl Recognizer from the Marketplace, then remove Audio Recognizer. Both
  on one source would both report what is playing.
- **What you learned is not carried over:** Vinyl Recognizer learns your records again as you play
  them (the first play of a record asks Shazam or AudD, as here).
- **Nothing else changes:** Audio Recognizer keeps working, with a notice at the top of its
  settings and in its log. It gets no more updates, and will be withdrawn from the Marketplace.

## 0.13.0 (2026-12-10)

After 0.12 the work went into what still went wrong on real records: live albums,
needle drops and track lengths. Tested on many hours of vinyl (new and known records, live and
gapless sides, needle drops, lifted needles, Wi-Fi dropouts, player switches, restarts).

### ⚠️ Worth knowing

- **Requires Music Assistant 2.11 or later** (until 2.11.0 is out: the 2.11 beta or Nightly). The
  provider stays **beta** until other users have run it for a while; 1.0 follows then.
- **No database upgrade:** your learned fingerprints are kept as they are, and going back to
  0.12 still works.
- **Lengths measured before this version are not compared with new ones** (see *Measured track
  lengths* below): on records without silence between tracks, a track change can be late once
  more on the next play of a side, until each track's length has been measured twice again.

### Improved

- **Live records and needle drops: the position in the song is found more often.** When the
  provider recognizes a track but doesn't know where in the song you are, it asks AudD once. AudD
  often misses live recordings, so it now tries up to 5 times while the track plays (was 2): in
  our recordings, AudD's 3rd to 5th tries still succeeded in about a third of the cases. Only for
  such tracks, once per track until AudD answers.
- **A position the provider doubted is kept when the track ends where it said.** After a gap, a
  weak local match that puts you far into a song is not trusted at first (the song is assumed to
  start with the music). When the track then ends exactly where that position predicted, it was
  right: it is now remembered, so the next play of the track knows its position too.
- **Measured track lengths are compared fairly again.** Since 0.12 the silence threshold is
  learned, and a fade-out reaches a higher threshold a few seconds earlier, so lengths measured
  before and after 0.12 did not agree and were not adopted. Each measured length now remembers
  the threshold it was measured at, and only lengths measured at about the same threshold are
  compared. The first new measurement of a track therefore never pairs with an old one.
- **Live records: a measured length is adopted sooner.** On a record without silence between
  tracks, a track's end is measured where the next song turns out to start, somewhere in the
  applause; two such measurements of the same track now count as the same length within 6
  seconds (was 3). In our test a live track measured 330 and 334 seconds, against 396 from AudD
  (another concert), and the next title came a minute late at every play; it now changes on time.
- **A needle drop into a new track no longer delays the next, known one.** When AudD identifies
  a track you dropped the needle into, its position says where the track will end. The provider
  now also listens at that moment itself: when it recognizes the next track there (one it has
  learned before), the track change is made without asking AudD again. When AudD missed that
  check, the next title could come about a minute late.

### New

- **Forget the learned speed** (advanced setting, a button): starts the automatic speed
  calibration from scratch for every source. The next track that is recognized locally is tried
  at other speeds at once (usually about 10, at most about 25 AudD requests per source); because
  AudD knows that track, only the right answer can set the speed. *Check the learned speed
  again* remains the gentler choice: it keeps a speed that still works.
- **Hardware guide** ([docs/hardware.md](docs/hardware.md)): ways to get a turntable into Music
  Assistant (a USB turntable on an ESP32-S3 board, the Apollo CAST PRO-1, VBAN from a computer),
  with the setup we test on and tips for the input level.

## 0.12.0 (2026-12-05)

Works out of the box on more turntables, and playback stays smooth while it recognizes. The
provider is now marked **beta** instead of experimental.

### ⚠️ Worth knowing

- **Automatic speed calibration costs a one-off of usually about 10, at most about 25 AudD requests per source**, the
  first time AudD misses a track. Not spent when you have set a speed correction yourself (that
  value is the starting point). Turn it off under *Automatic speed calibration for AudD* to keep
  the old behaviour.
- **Your own silence thresholds are replaced by the learned ones** (the new setting *Automatic
  silence detection* is on by default). If you had changed *Silence threshold* or *Resume
  threshold*, turn the new setting off to keep using them. Until the noise level is learned
  (about one record side per source), the default thresholds apply.
- **Two Python settings of the whole Music Assistant process change while a source is being
  recognized**, and are put back when the last session ends: Python's periodic memory clean-up
  then skips the objects that already existed (a full clean-up runs in the silence between tracks
  instead), and threads hand over to each other every 1 ms instead of every 5 ms. Both keep Music
  Assistant's main loop on time; see *Smoother playback* below.

### Improved

- **Smoother playback while recognizing.** Some listeners heard short hiccups, mostly while an
  unknown track was being looked up: Music Assistant's main loop was late, and the live input then
  gets a short gap of silence. Three causes were found and fixed. (1) Whenever the main loop
  briefly let go of Python's lock, a busy background thread kept it for up to 5 ms, many times per
  second of audio: on a Home Assistant Blue, the work for one second of audio took ~110 ms instead
  of ~3 ms while the recognizer compared fingerprints; threads now hand over every 1 ms while a
  source is recognized (26 ms in the same test). (2) Python's periodic memory clean-up paused all
  of Music Assistant for ~0.3 s, sometimes in the music; it now walks only new objects during the
  music and does the full walk in the silence between tracks. (3) Freeing the memory of a long
  unknown track paused the main loop for ~0.16 s when the track ended; this now happens bit by bit
  in the background. Over an afternoon of test records (about 2 hours, including a 7-minute track
  AudD doesn't know and a live record without gaps), one pause long enough to hear was left in
  the music (0.13 s, at the start of a session), where the same unknown track alone had given
  about eight before.
- **One odd sample no longer resets the learned speed.** When the speed was checked on a track
  with a quiet intro, the search found a window 1 % away from where ten earlier identifications
  had put it, and replaced the learned speed. A check of a confirmed speed now moves it part of the
  way, as one identification does; a real speed change still gets there within a few tracks.

- **AudD finds your music without setting a speed correction.** AudD recognizes a sample only
  within about 1 % of the speed of the recording it knows, and most turntables run a little fast
  or slow: with a turntable ~1 % fast, AudD named 9 of 40 test samples at the original speed and
  29 of 40 at 1.5 % slower. The provider now finds that speed by itself: the first time AudD
  misses a track it tries the same sample at other speeds, takes the middle of the range where
  AudD names the song, and refines it with every later identification. Simulated on 40 samples
  measured at 12+ speeds, for turntables up to 3-4 % off: 75-82 % of tracks identified, against
  5-80 % with the fixed 0 % default.
- **A new turntable is noticed, an obscure record is not mistaken for one.** After 3 tracks in
  a row AudD did not identify, the next track recognized locally (one AudD knows) is sent once at
  the learned speed: if AudD still names it, nothing changes; if not, the speed is searched again
  on that track. The learned speed is shown in the settings, with a button *Check the learned
  speed again*; the manual speed correction is greyed out while calibration is on.
- **Track changes are found on any turntable, preamp or input level.** The silence between
  tracks was a fixed level (−45 dBFS), tuned on one turntable whose groove noise sits just below
  it. Simulated on 48 hours of recordings with 862 track gaps, a quieter input gave hundreds of
  false track changes and a noisier one found almost none. The provider now learns the noise level
  of each source in the quiet gaps between tracks (about one record side) and puts the thresholds
  just above it: 97–100 % of the gaps found in every simulated setup, the original unchanged. The
  learned level is shown in the advanced settings (*Automatic silence detection*, on by default).
- **Lighter on your server.** The provider used a fingerprint package that, to compute one
  spectrogram, also loaded plotting, image and audio-file libraries. Its fingerprint code is now
  part of the provider: about 27 MB less memory in Music Assistant, and ~48,000 fewer objects
  for Python's periodic memory clean-up, which pauses all of Music Assistant while it runs
  (about 50 ms shorter each time on a Home Assistant Blue). The fingerprints are exactly the
  same (checked on 144 windows of 12 real recordings, every hash): nothing is learned again.
  The requirement is now SciPy, which was already installed with the old package.
- **Fewer requests to Deezer.** When AudD's cover comes from Deezer, the provider checks with one
  small request (no audio) whether it is Deezer's empty "no cover" image. It also checked every
  stored Deezer cover again at every start of Music Assistant (82 requests on our test system),
  to clean up covers stored before that check existed (0.7). Those are long cleaned up, so the
  check at start-up is gone; Deezer is only contacted right after an AudD result with a Deezer
  cover.
- **The title goes sooner when the record has ended:** after 12 seconds of silence instead of
  30, Music Assistant shows your source again. Most pauses between tracks are 4 to 7 seconds and
  keep the title; in the test recordings about 1 in 16 track changes had a longer pause, where
  your source is shown for a few seconds before the next title.

### Fixed

- **A track that plays on past AudD's length no longer gets a false track change at every play.**
  AudD's length is sometimes that of another edit (a 4:54 edit of a 7-minute LP track, in our
  tests). When AudD's position in the song is already past that length, or the track plays on
  through the track change that length caused, the length is replaced by AudD's longer one or no
  longer used until it is measured on your record. A length measured on your record is never
  replaced this way.
- **A quiet moment inside a song is not taken as its end.** When the same song came back after a
  silence (a suite with a pause in it) or after you moved the needle back within it, that silence
  was measured as the song's length; now a gap only counts as an end once a different song follows,
  the next track is not recognized, or the silence lasts 20 seconds.

- **A missing track length is asked once, as documented.** A track recognized locally without a
  stored length gets one AudD request to learn it. When AudD knew no length for it either, that
  request was repeated at every play (2 of 296 tracks on our test system); the answer is now
  remembered and it is not asked again.

## 0.11.0 (2026-12-04)

Faster and lighter: a record you have played before is often named after 4 to 8 seconds instead
of 12 or more, new tracks get their AudD name a little sooner, and the recognizer does less work
while you listen.

### ⚠️ Worth knowing

- **No database upgrade this time.** 0.11 uses the same database format as 0.10; you can go back
  to 0.10 and keep everything that was learned.
- **AudD requests:** about 1 to 2 % more than 0.10 in our replays of all test recordings (the provider
  now waits less for an uncertain local match before asking AudD), plus **one request, once, for
  a known track whose position in the song is not known** (see *Fixed*). That one-off request is
  mostly for tracks learned before (live records, plays recognized only locally); a track learned
  from 0.11 on knows its position. Still one ~12-second mono sample per request, within the limit
  of 20 requests per track.
- **Privacy documentation completed:** the README now also mentions the small request (no audio)
  the provider has made since 0.8 to check whether a Deezer cover is Deezer's empty "no cover"
  image. Nothing changed in what is sent.

### Improved

- **Known records are named sooner.** The provider used to wait for 12 seconds of a track before
  its first local look; now it also looks after 4 and 8 seconds, on what it has heard so far.
  Replayed over all test recordings: 148 of 328 locally recognized tracks were named after 4 or
  8 seconds (60 after 4 s). On a real turntable, all 9 tracks of a known side after 4 to 8
  seconds.
- **New tracks get their AudD name sooner.** When a local look found a weak, uncertain match, the
  provider used to postpone AudD by 6 seconds to wait for it; that rarely paid off (about 5 times
  in 76 in real use). It now only waits for a clearly better match, so about 6 seconds are saved
  on many new tracks.
- **Lighter while you listen.** A track whose parts two earlier plays already cover is not
  learned again (about a fifth less work during known records, no change in recognition), and
  long unknown stretches keep much less in memory.

### Fixed

- **A wrong title after a few seconds.** A short early look could accept a wrong track when all
  its matching fingerprints came from one brief moment of sound. A quick match now needs
  fingerprints from at least two moments; a match confirmed by a second look must find new
  fingerprints, not the same ones again. Seen once on a real turntable (an Everly Brothers track
  named as a Jim Croce track after 4 seconds); in all replays no wrong title from these rules.

- **The next title on a live record came minutes late after a needle drop.** On records without
  silence between tracks the provider finds the end of a track from where it started plus its
  length. A track recognized locally only knew where it started when an earlier play had stored
  it; otherwise it assumed the track started where you dropped the needle, and every following
  title came that much too late (on a real live side: 3.5 minutes). Such a track now asks AudD once
  where it is (when the local evidence has not settled it 24 seconds after recognition), and the
  position is stored for later plays. Tested on the same side offline: the next track's boundary
  moved to the moment it really began. Live versions stay hard: AudD often doesn't recognize them
  and reports the length of another version, so on a live record a title can still come late;
  it improves with every play, and version 2 (your record's own track list) is the real fix.
- **One track for 'Title - Live' and 'Title (live)'.** AudD returns both spellings of the same
  recording; they are now one track (the database is updated on the first start, nothing is lost).

### Documentation

- The README is shorter: why this recognizer, installation, privacy and a summary of disk space;
  the details (what to expect and tips, AudD costs and requests, settings, limitations, questions,
  troubleshooting and log lines, disk space) moved to the `docs/` folder, linked from the README.

### Logs

- New INFO line once per track when known parts are skipped: `not learning the parts of ... that
  2 earlier plays already cover`.
- Local match lines show `moments=` (how many distinct moments of sound the match is based on).
- `Asking AudD for the position of ... (recognized locally)` and, after a needle drop, `AudD and the
  local evidence agree: ... started Ns before this passage`.

## 0.10.0 (2026-11-26)

More reliable and lighter: fewer wrong titles, no more hiccups in the music caused by the
recognizer, a track that survives a Wi-Fi drop, and a database that is upgraded in place.

### ⚠️ Worth knowing

- **The fingerprint database is upgraded on the first start** (a new column; takes a fraction of
  a second, nothing is lost; the log says `Fingerprint database upgraded from schema version 1 to
  2`). **Going back to 0.9 afterwards starts with an empty database:** 0.9 cannot read the new
  format and sets the file aside as `fingerprints.sqlite3.incompatible` in the provider's data
  folder (kept, not deleted). Stay on 0.10 or later to keep what was learned.
- **A source must allow analysis.** In the source list, a source whose own setting *Allow
  analysis of the audio input* is off is now marked *(analysis not allowed)* and greyed out.
  Turn that setting on in the source's own settings (the Sendspin player with the audio input,
  or the VBAN Receiver) to choose it.
- **AudD requests:** usually unchanged. A few new checks can each cost one extra request, and all
  of them count within the existing limit of 20 requests per track, never closer than 30 seconds
  apart (see *Changed* below).

### Improved

- **No more hiccups in the music caused by the recognizer.** Music Assistant runs every provider
  in one process; when the recognizer kept it busy too long, the live input got short gaps of
  silence (about 0.1 s) that you could hear on your speakers. Fingerprinting and adding up the
  evidence now take a fraction of the work (identical fingerprints), heavy work is kept off
  Music Assistant's main loop, and Python's memory clean-up is done in the silence between
  tracks. In tests: before, 46 audible hiccups in 40 minutes of a live record; now usually none
  in the music on a whole side.
- **Fewer wrong titles.** A match that adds up over several checks now also needs enough
  fingerprints of the ordinary kind (not only the extra ones stored for the first 30 seconds).
  Replayed over all test recordings: 7 wrong titles in 318 known tracks before, 0 now; a few
  tracks are recognized via AudD a little later instead (~15 s).
- **A Wi-Fi drop no longer ends the track.** When the audio input reconnects, Music Assistant
  delivers silence for a while (in a test, Wi-Fi off for 30 seconds gave 45 seconds of
  silence). An identified track now continues through up to 60 seconds of such digital silence:
  the title stays and nothing is asked again. Longer still ends it as before.
- **AudD gets cleaner samples.** When the stream has many short dropouts (for example on weak
  Wi-Fi), the provider waits once for a cleaner moment before sending a sample.
- **Needle drops on records without gaps:** when AudD's position in the song says the track you
  dropped the needle into has already ended, AudD is asked once more at that moment (up to 3
  tries), so the next track gets its own title instead of running on under the old one.
- **A title with an implausible position** (about 4 % of AudD answers, e.g. a hidden track that
  shares an intro) is checked once more a little later.
- **Track lengths on gapless records:** the length of a track is also measured when the next
  track starts without a gap, so the end of the next play is found more precisely.

### Changed

- Every setting now has a help text (the "?" in the settings).
- **Troubleshooting** (advanced): *Maximum recording* now goes up to 240 minutes (was 1440).
  With *Record the input stream* on, the provider also keeps one extra copy of the fingerprint
  database in its data folder (about the size of the database), so that the next recording can
  start without copying it again; and it logs short timing lines about its own work.
- Fixed: the README said no audio of known tracks is sent to AudD; a known track without a stored
  length is sent once (0.9 behaviour, now documented).

## 0.9.0 (2026-11-21)

Records without silence between tracks, live records, long pieces and needle drops now work much
better; fewer wrong titles and duplicates; and the provider shows where you are in the song.

### New

- **Where you are in the song:** when the provider knows where the song started and how long it
  is, Music Assistant shows the position and length (a progress bar), adjusted to your turntable's
  speed correction.
- **Records without silence between tracks** (live albums, continuous sides): the provider uses
  the track length to work out when a track should end, stops learning just before it and starts
  listening for the next track even without a gap (log: `Track boundary (no gap)`). When the next
  track is recognized, it corrects where the previous one really ended and keeps what was learned
  for the right track.
- **Track lengths measured on your record:** the length of a track is measured at its end (a
  silence or the next track); a length measured twice replaces AudD's, which is often that of
  another edit. A track recognized locally that has no length yet gets one AudD request, once, to
  learn it.
- **Long pieces are learned whole** (up to 30 minutes when the start and length are known; until
  now learning stopped after 10 minutes, so the second half of an 18-minute suite was never
  learned).
- **Needle drops:** when you put the needle down in the middle of a track, it is recognized as
  before; the provider now also works out *where* in the song you are, usually 10–20 seconds
  later, and Music Assistant jumps to that time. Dropping the needle mid-track no longer pushes
  earlier, complete plays out of the database.
- **AudD finds more of your records:** AudD often holds several uploads of one recording that
  differ by 1–2 % in speed. When AudD misses a track, the next tries alternate between your speed
  correction, 1 % slower and 1 % faster, at no extra requests. On a long unknown stretch AudD is
  now asked up to 20 times (was 8); the new advanced setting *Ask AudD more often (live and
  gapless records)* asks every 30 seconds instead of 90.
- **No stale title:** when a new track is not recognized at the first check, Music Assistant shows
  your source again instead of the previous track; also after 30 seconds of silence (the record
  has ended).
- **Merging duplicates** (advanced): `scripts/merge-tracks.sh` merges two tracks AudD named in two
  ways; the other name is remembered.
- **Troubleshooting** (advanced): *Maximum recording (minutes)* (default 60, up to 1440 = 24
  hours); every recording gets the recognizer's log of that session; a silence of 30 seconds or
  more starts a new recording; recordings are **deleted automatically 3 days after they started**.
  *Save AudD samples for debugging* keeps the last 250 samples (was 40).

### Changed and fixed

- **Fewer wrong titles:** a single local check needs 6 matching fingerprints (was 5) to show a
  title at once, two weak checks must point at the same moment of an earlier play, and an unknown
  track needs more evidence the longer it plays without AudD. (In tests one song of another record
  reached 5 by chance, and a Kurt Vile track was briefly shown as Barry White.)
- **No false track ends:** AudD's position from another edit of a recording (e.g. a 7:18 version
  of a 5:13 single) no longer ends the track mid-song; a quiet moment inside a song is recognized
  as such (the song goes on, and it is not taken for the track's length); a song that repeats
  itself can no longer put its end minutes too early.
- **Fewer duplicate tracks:** edition suffixes such as *(Album Version)*, *(Original Album
  Version)* or *(2016 Remaster)*, commas and other punctuation, and square brackets no longer make
  a separate track. Existing duplicates are merged when the provider starts. *(Live)*, *(Remix)*
  or *(Radio Edit)* still count as different recordings.
- **Stream dropouts** (a second or two of digital silence from the audio input) no longer split a
  track; longer digital silence (over 10 seconds) still ends it.
- When a passage started on the tail of the previous track, that tail is no longer learned under
  the new song; a measured length no longer depends on the speed correction setting.
- *Recognize all live audio sources* is now an advanced setting, after *Audio sources to
  recognize*: choosing your turntable is the normal way. If you had it on, it stays on.

### ⚠️ Worth knowing

- **Music Assistant moved the Sendspin input** from the *Sendspin Source* plugin into the Sendspin
  provider (Nightly of 2026-11-19 and later, and 2.11.0b10). A turntable selected under the old
  plugin keeps being recognized; re-select it once under *Audio sources to recognize* to make that
  permanent. *Allow analysis of the audio input* (on by default) is a setting of the Sendspin
  player that has the input.
- Tracks learned before this version have no stored length yet: expect about one AudD request
  per known track, once, the first time you play it again.

## 0.8.0 (2026-11-18)

Records you have played before are now recognized locally much more often and faster, so fewer
AudD requests are needed. Tested on a real turntable (two LP sides, 11 tracks played before):
**8 of 11 recognized locally, on average after ~16 seconds**, no wrong titles. On the same Barry
White side, 0.7 recognized 1 of 6 tracks locally; 0.8 recognized 5 of 6.

### ⚠️ Worth knowing

- **Disk space:** the new fast start (on by default) stores the first 30 seconds of every track
  with more fingerprints: about **35 % more disk space** for the fingerprint database (roughly
  0.7 MB per play of a 3-minute track instead of 0.5 MB). Turn off "Faster recognition at the
  start of known tracks" in the provider settings if you prefer a smaller database.
- Nothing else to do: your existing database is kept, and tracks you learned before also benefit
  (fully from the next time you play them).

### New

- **Faster recognition at the start of known tracks** (setting, on by default). The first 30
  seconds of every track are stored with more fingerprints, so a record you play again from the
  start is usually recognized locally within **12–18 seconds** instead of ~25 s, and without an
  AudD request. Measured offline on a real recording (Barry White, played twice): on the second
  play 5 of 6 tracks were recognized locally (before: 1 of 6), AudD requests 5 → 1, no wrong
  titles. Costs about **35 % more disk space**; turn it off for a very large collection. Tracks
  you learned before benefit from the next time you play them.

### Improved

- **Known tracks are recognized more reliably, also on a worn or slightly different play.** On
  vinyl only a few fingerprints repeat exactly on every play, so the provider now adds up the
  evidence of a whole track, but only fingerprints that line up *in time* with an earlier play
  (a real replay keeps the same timing; coincidental matches don't). Measured offline on three
  real recordings: replays recognized locally after **18–24 seconds**, including tracks that
  previously needed AudD or were not recognized at all, and **no wrong titles** in ten unknown
  tracks of 3–5 minutes each. This replaces the 0.7 rule that summed votes over the last four
  lookups without checking the timing.
- When AudD is due but local recognition is already close to a known track, the provider waits
  one more moment for local confirmation instead of spending an AudD request.


### Fixed

- **More missing album art.** Some ordinary-looking Deezer cover links turn out to redirect to
  Deezer's empty "no cover" image. The provider now checks a Deezer cover once when AudD provides
  it (a single small request to Deezer's image server) and ignores it when it is empty, so a real
  cover can fill it in later. Covers stored earlier are checked once at startup.
- No more harmless "invalid escape sequence" warnings from a dependency (pydub) in the Music
  Assistant log on the first start after installing or updating.

## 0.7.0 (2026-11-18)

Much better recognition on real vinyl, a database that stays small, and tools to find out why a
track isn't recognized. Tested on a real turntable: with the new speed correction **10 of 10
tracks were identified** (before: about 6 in 10), with **0.9 AudD requests per track** (before:
about 3) and in **~27 seconds** (before: ~56 s); known tracks were recognized locally in ~20–25 s.

### ⚠️ Action needed: choose your audio source

- **"Recognize all live audio sources" is now off by default**, following the Music Assistant
  maintainers' advice: you choose which live sources (e.g. your turntable) are analysed.
  **If you never changed this setting, recognition stops after the update until you open the
  provider's settings and select your source** under "Audio sources to recognize" (or turn
  "Recognize all live audio sources" back on). The log tells you when a source is skipped, and
  warns at startup when no source is selected.

### New

- **Speed correction for AudD (%)** (advanced setting, default 0). AudD is sensitive to a
  turntable's speed: a turntable running slightly fast made AudD miss about 4 in 10 tracks,
  including well-known ones. Samples sent to AudD can now be played a little slower or faster;
  local recognition is not affected. **For a turntable that runs fast, start with -2.** The README
  explains how to measure your turntable with a phone app.
- **Debugging aids** (advanced settings, off by default): *Save AudD samples for debugging* keeps
  the last 40 samples sent to AudD with their outcome and measurements; *Record the input stream
  for debugging* records the live input (up to 60 minutes). A no-match now logs AudD's reason.

### Improved

- **Faster local recognition of replays.** Weak but genuine matches now add up over consecutive
  lookups of the same track, so a replay is often recognized without asking AudD.
- **The database stays small.** Each track keeps the fingerprints of its **two most recent plays**;
  older plays are removed automatically (suggested by the Music Assistant maintainers).
- **Updates can never stop the provider because of the database.** An incompatible or damaged
  database file is moved aside (`fingerprints.sqlite3.incompatible`) and a new one is started.
- **Removing the provider also removes its fingerprint database.**
- Clearer logs: every identification says how and when (`Identified … via local after 22s`).

### Fixed

- **Repetitive audio could look like a strong local match.** In music with a repeating pattern
  (a drum machine, a held note) one fingerprint repeated in a sample counted as several votes, so
  one accidental match could look strong enough to show a wrong title. Each distinct fingerprint
  now counts once. (Found in a test with *In the Air Tonight*; no wrong title was shown.)
- **The album no longer jumps between plays.** AudD often names a different compilation album on
  every identification; the first stored metadata is now kept and later results only fill in what
  is missing. The ISRC (recording code) is stored when available.
- **Missing album art on some tracks.** Deezer's empty "no cover" image was stored as artwork. It is
  now ignored, a real cover can replace it, and stored placeholders are cleaned up at startup.
- Quiet passages no longer log a harmless "divide by zero" warning.

### Hardening

- A learned window with an abnormal number of fingerprints is not stored, so a noisy or broken
  source can't blow up the database.

## 0.6.0 (2026-11-17): first public release

First release of **Audio Recognizer: AudD + Local Fingerprints** as a Music Assistant community
provider. It recognizes the music playing on a live audio source, such as a turntable, and
shows title, artist, album and artwork on the player. It learns your music as you play it, so
records you've played before are recognized locally, without an external service.

### Requirements

- **Music Assistant Nightly** (2.11 development builds from November 2026 or later). For now this
  is required: live audio source analysis is not in a stable or beta release yet.
- A live audio source that allows audio analysis, such as *Sendspin Source* or *VBAN Receiver*.
- An **AudD API token** to identify music that hasn't been learned yet. AudD is a paid service with
  a free trial (300 requests in 14 days); see [audd.io/pricing](https://audd.io/pricing/). Without
  a token, only already-learned tracks are recognized.

### Features

- Recognizes music on live audio sources through Music Assistant's official audio-analysis API.
  No changes to Music Assistant are needed.
- Local recognition first: Panako fingerprints (via audalign), stored at a deterministic 6.25%
  density in a local SQLite database that survives restarts.
- AudD as discovery service for unknown tracks. Requests are throttled per track and per
  stream, and back off only on real errors.
- Learns every track it identifies, including its start, for future local recognition.
- Track changes are detected from the silence between tracks. A track never "recognizes
  itself" from fingerprints learned seconds earlier.
- Works whether Music Assistant plays the source at 44.1 or 48 kHz (fingerprints are
  normalized to one rate).
- Artwork from Apple Music, Spotify or Deezer when AudD provides it.
- Settings: AudD token, which sources to recognize, and (advanced) silence detection
  thresholds. English and Dutch texts.

### Known limitations

- **Records without silence between tracks** (DJ mixes, live albums, continuous sides,
  crossfades) **are not supported yet.** The previous title stays on screen, and the next track
  may be learned under the previous track's name. Turn the provider off for such records.
  Support is planned.
- The album shown is AudD's, often a digital compilation rather than the LP you are playing.
- Recognition can take 30–60 seconds into a track. A replayed track is recognized locally,
  sometimes only after ~45 seconds; faster local recognition is planned for the next version.
- Learned tracks can't be viewed or removed individually yet.
- The last track stays visible during silence until the next one is recognized. The time shown
  on the player is the time since the source started, not the position in the song.

### Privacy

Only ~12-second audio samples of music that isn't recognized locally are sent to AudD,
together with your API token. Local fingerprints are computed by this provider, stay on your
Music Assistant server, and are never uploaded.
