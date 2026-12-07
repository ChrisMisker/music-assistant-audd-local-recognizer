# Settings

| Setting | Meaning |
|---|---|
| **AudD API token** | Needed to identify new music. Optional if you only want local recognition. |
| **Audio sources to recognize** | **Choose your source here** (e.g. your turntable). Nothing is recognized until you do. |
| *Advanced:* **Recognize all live audio sources** | Off by default. Turn on only if every live source that allows analysis should be recognized; normally you choose your sources above. |
| **Automatic speed calibration for AudD** | On by default (from 0.12). The first time AudD misses a track, the same sample is tried at other speeds (a one-off of usually ~10, at most ~25 requests per source); later identifications refine the speed. Off: the fixed correction below is used. |
| *Advanced:* **Check the learned speed again** | A button, for a new turntable, cartridge or speed adjustment: the next track recognized locally is sent to AudD once at the learned speed; if AudD no longer names it, the speed is searched again on that track and the learned speed moves part of the way towards the result (like an identification), so one odd sample cannot throw it away. Happens by itself after 3 tracks in a row AudD did not identify. |
| *Advanced:* **Forget the learned speed** | A button (from 0.13): starts the calibration from scratch for every source, at 0 %; the next track recognized locally (AudD knows it, so its answer can be verified) is tried at other speeds at once (usually ~10, at most ~25 requests per source). *Check the learned speed again* is usually the better choice: it keeps a speed that still works. |
| **Learned speed for AudD** | Read-only, shown while automatic calibration is on: the speed learned per source, e.g. *Sendspin: Lenco -1.45 %*; *(?)* = found once, not confirmed yet. |
| **Faster recognition at the start of known tracks** | On by default. Stores more fingerprints of the first 30 seconds of every track, so a replay is often recognized within 4–8 s without AudD. Uses ~25 % more disk space. |
| *Advanced:* **Automatic silence detection** | On by default (from 0.12). Learns each source's noise level in the quiet gaps between tracks (about one record side) and puts the thresholds just above it: audio up to 4 dB above it counts as silence, 14 dB above it the music has started again. Until then the defaults below apply. Off: the fixed thresholds below are used. |
| *Advanced:* **Learned noise level between tracks** | Read-only, shown while automatic silence detection is on, per source, e.g. *Sendspin: Lenco -48.6 dBFS (silence below -44.6)*. |
| *Advanced:* **Silence threshold (dBFS)** | Greyed out while automatic silence detection is on. Audio at or below this level counts towards a track gap (default −45). |
| *Advanced:* **Resume threshold (dBFS)** | Greyed out while automatic silence detection is on. Audio at or above this level ends a gap (default −35). |
| *Advanced:* **Minimum track gap (seconds)** | How long the silence must last to count as a track change (default 2). |
| *Advanced:* **Speed correction for AudD (%)** | Greyed out while automatic calibration is on. Default 0. AudD's samples are played this much faster or slower (e.g. **-2** for a turntable that runs ~2 % fast). With automatic calibration on, a value other than 0 is the starting point (no calibration requests) and the learned speed is used afterwards; with it off, this value is always used and retries also try 1 % slower and faster. Local recognition is not affected. |
| *Advanced:* **Record the input stream for debugging** | Off by default. Temporarily records the live input exactly as the recognizer receives it (WAV, ~10 MB per minute), plus the recognizer's log of each session and a copy of the fingerprint database at its start (about the size of the database; one more copy is kept between sessions), in the provider's data folder, up to the maximum below; then it stops. For troubleshooting recognition only: every recording is deleted automatically 3 days after it started (meanwhile it is included in Home Assistant backups). |
| *Advanced:* **Maximum recording (minutes)** | Total length of all recordings kept (default 60, up to 240 = 4 hours; ~10 MB per minute). |
| *Advanced:* **Save AudD samples for debugging** | Off by default. Keeps the last 250 samples sent to AudD (WAV, plus their outcome and level/clipping/left-right measurements) in the provider's data folder, for troubleshooting. They stay on your server. |

The defaults were tuned on a real turntable; automatic silence detection adapts them to yours.
With it off, only change the thresholds if track changes are missed (raise the silence
threshold) or detected inside quiet passages (lower it, or raise the minimum gap).

[Back to the README](../README.md)
