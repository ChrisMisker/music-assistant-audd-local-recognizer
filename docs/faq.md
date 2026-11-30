# Questions

**I bought a new turntable (or cartridge, phono preamp, audio interface). Do I need to start over?**
No. The local fingerprints describe the music, not your equipment, and are designed to tolerate
differences in sound, volume and small speed variations. Local recognition may be a bit slower
at first. If a track isn't recognized locally, it is identified via AudD again and re-learned
with your new equipment, and older plays are replaced over time automatically. At worst the
switch costs some extra AudD requests, once per track.

**I play a different pressing of the same album.** Same as above: the same recording is usually
recognized; otherwise it is identified via AudD once and learned.

**AudD doesn't recognize many of my tracks, even well-known ones.** Check your turntable's
speed: AudD is sensitive to it, while local recognition is not. In our tests a turntable that ran
a little fast made AudD miss about 4 in 10 tracks; samples played 2 % slower were recognized.
1. Measure the speed with a phone app, e.g. the free
   [Turntable Speed](https://apps.apple.com/app/id1604670976) for iPhone: put the phone on the
   platter while it turns. It shows the average speed, e.g. *33.61 rpm / +0.82 %*.
2. If you can, adjust the turntable's speed (many have a speed trim screw); this also makes your
   records sound right.
3. Otherwise set **Speed correction for AudD** (advanced setting). Note that the right value is
   not simply the measured deviation: in our test (turntable at +0.82 %) AudD did *not* recognize
   the sample at -0.8 % or -1 %, but did at **-2 %** and -4 %. AudD seems to need the audio
   slightly slower than the exact speed. **For a turntable that runs fast, start with -2 or -3.**
4. You don't need to find a perfect value: AudD knows several uploads of many recordings, and they
   can differ by 1–2 % in speed (in our tests one Barry White single was found at -2 % in one part
   of the song and only at -3 or -4 % in another). From 0.9, when AudD misses a track, the next
   tries use your setting, then 1 % slower, your setting, 1 % faster, and so on, at no extra
   requests.

[Back to the README](../README.md)
