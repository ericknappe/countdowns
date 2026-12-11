# Greatest Songs from Movies & TV

A static dashboard adapted from the repository's single-file countdown engine. The poller updates the countdown snapshot; the dashboard joins it with a separate media-links sidecar so manually enriched links are never overwritten.

## Data files

- `data/cd2026.json` is the countdown snapshot. The checked-in file is the starting sample; the Mac poller replaces it only when the fetched XPN data changes and then commits/pushes that file.
- `data/media-links.json` contains optional YouTube, Spotify, and Apple Music links keyed by the source song `id`. The poller never changes this file.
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
      "youtube": {
        "video_id": "VIDEOID1234",
        "url": "https://www.youtube.com/watch?v=VIDEOID1234&t=169s",
        "embed_src": "https://www.youtube.com/embed/VIDEOID1234",
        "search_url": "https://www.youtube.com/results?search_query=ARTIST+SONG+MOVIE"
      }
    }
  }
}
```

Optional YouTube timestamps in `url` (such as `t=169s`, `t=2m49s`, or `t=169`) or `embed_src` (`start=169`) set the starting point for both the embedded video and the Open in YouTube link. The timestamp in `url` takes precedence when both are supplied for the same video ID. No timestamp is required for ordinary videos.

When a YouTube video ID is available, the floating player uses a thumbnail derived from that ID as a loading poster; no separate thumbnail files are needed. The **Play YouTube** action attempts muted playback as soon as the player is ready. The **Turn sound on** control unmutes it; that choice is remembered in the browser for later YouTube videos. If browser policy blocks playback, the player prompts the user to start it from YouTube's controls. The poster notes that YouTube may show ads. If an entry has only `search_url` (or no YouTube data), the dashboard offers a **Search YouTube** link instead; Spotify and Apple Music remain available when present.

## Directors and creators

The optional `data/artist-attribution.json` sidecar is loaded at startup only. Artist chart counts and artist filters use a song ID entry in `song_overrides` first, then an exact artist credit match in `artist_mappings`, then the original artist. Each mapped artist receives one count per song. Original artist credits remain unchanged in song displays and media links. If the sidecar is missing, the dashboard uses the original artist credits.

`data/production-metadata.json` is an independent production metadata sidecar. The dashboard reads it once at startup, joins its production `song_ids` to countdown song IDs in memory, and uses the directors (or creators when directors are absent). Each person receives one count per associated song, including on jointly credited productions. Uncredited songs are omitted from this chart. The panel supports the existing chart filters and playlist exports, and can be linked with `?song=247#panel-directors`. If the sidecar is unavailable, the rest of the dashboard remains usable. Update the metadata independently; it is not included in the five-minute polling process.

## Popular Franchises & Universes

The existing production metadata load also reads optional `franchises` and `universes` arrays. The chart counts distinct countdown song IDs per category and displays a category only after at least two distinct productions are represented at the selected countdown position. Overlapping memberships are intentional; duplicates within a category are ignored. Click a chart entry to filter Results and playlist exports to the same songs at the selected rank. Use `#panel-franchises` to link directly to the panel. Missing or unclassified production metadata requires no special handling. The Song Release Years panel is disabled in screen mode to make room; its underlying implementation remains available.

## Polling and open dashboards

A macOS LaunchAgent runs `scripts/poll_countdown_macos.py` every five minutes. The script makes requests only from 8 a.m. through 7:59 p.m. `America/New_York` time. It checks the source JSON, compares it with `data/cd2026.json`, and commits/pushes only when the contents change. It stages no other file and leaves `media-links.json` untouched. The Mac must be logged in, awake, and online.

The local push uses the owner's GitHub SSH credential and triggers the existing branch-based GitHub Pages publishing setup. Do not switch Pages to GitHub Actions for this polling method, and do not run the unneeded GitHub Actions poller at the same time.

Open dashboards check the published JSON snapshot and link sidecar every five minutes during the same Eastern-time window. When data changes, they name newly added ranks and offer a **Reload dashboard** button. Reloading preserves the selected rank when it is still present. Browsers do not poll WXPN directly.

GitHub Pages branch publishing can take time to appear. The poller checks the active time window before fetching, so LaunchAgent's idle runs outside the window make no network request.

## Share a song or specific panel

Select a song with the countdown slider, then choose **Share Song** in the Current Song panel. On supported mobile devices this opens the native share menu; on desktop it copies the song URL to the clipboard. If clipboard access is unavailable, the URL is shown for manual copying. The link uses the current site's address and `?song=247` (with the selected panel fragment when present). Opening it selects the song without starting playback.

Add a panel's HTML ID as the URL fragment to bring that panel to the top, expand it, and highlight it. On mobile, it becomes the first panel and **Current Song** moves to second. Add a song rank as a query to open on that song; the compact `?593` form and the named `?song=593` form are both supported:

```text
https://ericknappe.github.io/countdowns/greatest-movies-and-tv-songs/?593#panel-artists
https://ericknappe.github.io/countdowns/greatest-movies-and-tv-songs/?song=593#panel-artists
```

The rank and panel can be combined. GitHub Pages does not route an arbitrary trailing path such as `/593` to this dashboard, so use the query form there. A numeric final path segment is also understood if a web server is configured to serve the dashboard for that path. Other panel IDs include `panel-movie-years`, `panel-artists`, `panel-years`, and `panel-genres`. The normal layout is used when there is no valid panel fragment.

On touch devices and narrower layouts, the **Panel** picker below the song slider provides the same navigation without requiring someone to know the panel IDs. Choosing a panel also updates the URL, so the selected view can be shared.

See `MAC_POLLING.md` for installation, logs, and rollback.

## Run locally

From the repository root, start a static server:

```bash
python3 -m http.server
```

Open `/greatest-movies-and-tv-songs/` in a browser. The dashboard fetches JSON files, so do not open it with `file://`.

To run the poller manually:

```bash
python3 greatest-movies-and-tv-songs/scripts/poll_countdown.py
```
