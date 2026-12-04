# Greatest Songs from Movies & TV

A static dashboard adapted from the repository's single-file countdown engine. The poller updates the countdown snapshot; the dashboard joins it with a separate media-links sidecar so manually enriched links are never overwritten.

## Data files

- `data/cd2026.json` is the poller's source snapshot. It currently contains the provided initial sample (ranks 820–885); the first successful scheduled poll replaces it with the current XPN JSON.
- `data/media-links.json` contains optional Spotify, Apple Music, Deezer, and Bandcamp links keyed by the source song `id`. The poller never changes this file.
- `data/media-links.example.json` shows the sidecar format. Its IDs and provider links are placeholders, not playable links.

Each sidecar entry is sparse: include only provider fields you have. For example:

```json
{
  "schema_version": 1,
  "updated_at": "2026-12-04T06:17:00Z",
  "tracks": {
    "6648": {
      "spotify": {
        "id": "SPOTIFY_TRACK_ID",
        "url": "https://open.spotify.com/track/SPOTIFY_TRACK_ID",
        "embed_src": "https://open.spotify.com/embed/track/SPOTIFY_TRACK_ID"
      },
      "applemusic": {
        "url": "https://music.apple.com/us/song/APPLE_SONG_ID",
        "previewUrl": "https://audio-ssl.itunes.apple.com/EXAMPLE_PREVIEW.m4a"
      },
      "deezer": {
        "id": "DEEZER_TRACK_ID",
        "url": "https://www.deezer.com/track/DEEZER_TRACK_ID",
        "embed_src": "https://widget.deezer.com/widget/auto/track/DEEZER_TRACK_ID"
      }
    }
  }
}
```

## Polling and open dashboards

The workflow at the repository root (`.github/workflows/poll-greatest-movie-songs.yml`) polls XPN every five minutes from 8:00 a.m. through 7:55 p.m. `America/New_York` time. It writes and commits `data/cd2026.json` only when the response changes. It leaves `media-links.json` untouched. The `t` query value is refreshed using Unix minutes; the supplied `t=29939417` matches the minute of the URL's capture time.

An open dashboard checks the published JSON snapshot and link sidecar every five minutes during the same Eastern-time window. When data changes, it names newly added ranks and offers a **Reload dashboard** button. Reloading preserves the selected rank when it is still present. The browser does not poll XPN directly.

GitHub Actions scheduled jobs can be delayed. The poller checks the active time window again before fetching, so a delayed scheduled run after 8:00 p.m. is skipped. Scheduled workflow files must be on the repository's default branch, and the workflow needs permission to commit contents.

## Run locally

From the repository root, start a static server:

```bash
python3 -m http.server
```

Open `/greatest-movie-songs/` in a browser. The dashboard fetches JSON files, so do not open it with `file://`.

To run the poller manually:

```bash
python3 greatest-movie-songs/scripts/poll_countdown.py
```
