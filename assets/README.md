# Countdown Dashboards branding

Copy assets/branding/ into the root of the CountdownDashboards/countdowns Git repository (merge the directory, do not replace unrelated assets). Commit and push normally.

- Website: all six assets live under /countdowns/assets/branding/ on GitHub Pages.
- Organization avatar: upload icon-512.png in CountdownDashboards organization profile/settings.
- Repository: upload github-social-preview.png in countdowns → Settings → General → Social preview. This upload is separate from the Pages deployment.
- Bluesky profile avatar: upload icon-512.png if desired.
- Movies & TV: replace old OG and icon tags in greatest-movies-and-tv-songs/index.html (or actual HTML entry point) with movies-head.html. Keep unrelated head tags.

The default omits og:image to test compact Apple Messages previews. Slack and Bluesky choose their own fallback. To restore landscape previews, uncomment the optional four tags. Remove duplicate existing og:image and twitter:image tags before testing. Existing previews may be cached; test a fresh URL such as ?preview-test=1. Verify page and asset URLs after deployment.

The SVG master recreates the approved five-bar arrangement with two close leaders and three trailers. All PNGs use identical vector geometry scaled to canvas height. No vinyl or text.
