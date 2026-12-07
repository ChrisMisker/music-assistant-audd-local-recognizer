# Questions

**I bought a new turntable (or cartridge, phono preamp, audio interface). Do I need to start over?**
No. The local fingerprints describe the music, not your equipment, and are designed to tolerate
differences in sound, volume and small speed variations. Local recognition may be a bit slower
at first. If a track isn't recognized locally, it is identified via AudD again and re-learned
with your new equipment, and older plays are replaced over time automatically. At worst the
switch costs some extra AudD requests, once per track.

**I play a different pressing of the same album.** Same as above: the same recording is usually
recognized; otherwise it is identified via AudD once and learned. A compilation with another
mastering of the same song can be recognized more slowly (see [Limitations](limitations.md)).

**AudD doesn't recognize many of my tracks, even well-known ones.** Usually your turntable's
speed: AudD accepts a sample only within about 1 % of the speed of the recording it knows, while
local recognition does not mind. In our tests (40 samples, each sent at 12 speeds) a turntable
that ran a little fast got 9 of 40 recognized at the original speed and 29 of 40 at 1.5 % slower.

From 0.12 **automatic speed calibration** (on by default) finds this by itself: the first time
AudD misses a track, the same sample is tried at other speeds (0.5 % apart, up to ±5 %), the
middle of the range where AudD names the song becomes your speed, and every later
identification refines it. It costs a one-off of usually about 10, at most about 25 extra requests per source. The
log shows `Speed calibration: ...` lines.

**I have a new turntable (or adjusted its speed).** Press *Check the learned speed again* in the
advanced settings, or just play: after 3 tracks in a row AudD did not identify, the provider
checks the learned speed on the next track it recognizes locally (a track AudD knows). If AudD
still names it, the speed is fine and those tracks were simply unknown to AudD; if not, the
speed is searched again on that track, and the learned speed moves part of the way towards what
that search finds, as with an identification (from 0.12). An obscure record or one odd sample
(a quiet intro, for example) therefore never throws the learned speed away; a real speed change
gets there within a few tracks, because every AudD hit moves it further.

To start the calibration completely from scratch instead, press *Forget the learned speed* (advanced,
from 0.13): the next track recognized locally gets a new search at other speeds (usually about 10 requests);
because AudD knows that track, a wrong answer cannot set the speed.

If AudD still misses most tracks after calibrating, or you want to skip the calibration
requests:

1. Measure the speed with a phone app, e.g. the free
   [Turntable Speed](https://apps.apple.com/app/id1604670976) for iPhone: put the phone on the
   platter while it turns. It shows the average speed, e.g. *33.61 rpm / +0.82 %*.
2. If you can, adjust the turntable's speed (many have a speed trim screw); this also makes your
   records sound right.
3. Otherwise set **Speed correction for AudD** (advanced setting). With automatic calibration on,
   a value other than 0 is the starting point and no calibration requests are spent; with it off,
   your value is always used. Note that the right value is
   not simply the measured deviation: in our test (turntable at +0.82 %) AudD did *not* recognize
   the sample at -0.8 % or -1 %, but did at **-2 %** and -4 %. AudD seems to need the audio
   slightly slower than the exact speed. **For a turntable that runs fast, start with -2 or -3.**
4. You don't need to find a perfect value: AudD knows several uploads of many recordings, and they
   can differ by 1–2 % in speed (in our tests one Barry White single was found at -2 % in one part
   of the song and only at -3 or -4 % in another). From 0.9, when AudD misses a track, the next
   tries use your setting, then 1 % slower, your setting, 1 % faster, and so on, at no extra
   requests.

**Track changes are missed, or a quiet part of a track is taken as a track change.** From 0.12
*Automatic silence detection* (advanced setting, on by default) learns the noise level between
tracks of each source in about one record side; until then the default thresholds (-45/-35 dBFS)
apply. The `Analysis started` line in the log shows the thresholds in use, and *Learned noise level
between tracks* in the settings shows what was learned. On a very noisy input (groove noise or hum
not far below the music) a quiet fade-out can still end a track early: a cleaner connection, or a
higher input level, helps. With automatic detection off, set the thresholds yourself (see
[Settings](settings.md)).

[Back to the README](../README.md)
