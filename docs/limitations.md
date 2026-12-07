# Limitations

These are known and documented on purpose. Some are being worked on.

- **Records without silence between tracks are only partly supported** (live albums, continuous
  sides, crossfades, DJ mixes). Without a gap the provider can't hear the track change. Since 0.9
  it uses the track length that AudD reports: it stops learning a few seconds before the track
  should end, and a few seconds after that it starts listening for the next track, gap or not.
  When the next track is recognized, the provider corrects where the previous one really ended,
  and lengths measured on your record replace AudD's. From 0.12, when a track plays on past the
length AudD reported (AudD's length was another edit's), that length is replaced or no longer
used, so the false track change does not come back at every play. From 0.13, after a needle drop into a
  new track, the next track is recognized locally at the change when it has been learned before. Limits: until a track's length is measured,
  a few seconds of the next track can be learned under the previous name; real DJ mixes and long
  crossfades are not handled.
- **Live versions are hard.** AudD often doesn't recognize live recordings, and the length it
  reports is often that of another version (the studio recording or another concert). On a live
  record, after a needle drop or when you start in the middle of a track, the next title can then
  come up to a few minutes late. It gets better every time you play the record: the provider
  measures the real lengths on your record and, from 0.11, asks AudD once where a track is when it
  doesn't know (from 0.13 up to 5 tries when AudD misses; and a position the provider doubted is
  kept when the track ends exactly where that position said). The real solution comes with version 2, which will use your record's own track
  list (Discogs) and so know the lengths on your pressing.
- **One long track** (for example a 20-minute classical piece) works: it is recognized once and
  learned to its end when its start and length are known (up to 30 minutes); otherwise learning
  stops after 10 minutes.
- **The same song on two different records** (for example an album and a greatest-hits LP with
  another mastering) is stored as one track. When the second record sounds different enough, its
  plays match the first record's only weakly: that track is then recognized more slowly on it
  (up to about 30 seconds), and a needle drop into it may need AudD. The provider does not learn
  the second record's version while two plays of the first already cover the song. Different
  pressings of the same mastering are not affected.
- **The album shown is AudD's**, often a digital compilation rather than the LP you are
  playing. Audio recognition identifies the recording, not your pressing. Using your own
  record collection's metadata is on the roadmap.
- **Recognition takes a little time**: up to about a minute per track for new music, somewhat
  less for music you've played before. See [What to expect](what-to-expect.md).
- **During a short silence between tracks the last title stays visible.** After 12 seconds of
  silence (the side has ended, or an unusually long pause), or when the next track is not recognized at its first check,
  Music Assistant shows your source again.
- **The time shown on the player** is the position in the song when the provider knows where
  the song started and how long it is; otherwise it is the time since the source started.
- **Artwork is best effort:** taken from Apple Music, Spotify or Deezer when AudD provides it.
  Some recordings have none.
- **Live audio sources only.** Radio streams without song info are not supported yet.
- **The learned database can't be edited yet.** You can't view or remove individual learned
  tracks. Manual cleanup is on the roadmap. The database stays small on its own (at most about
  two plays of each part of a track are kept), and it is deleted when you remove the provider.

[Back to the README](../README.md)
