# GTA Loading Screen

A fun, GTA-style loading screen slideshow made for family. Illustrated scenes crossfade in random order with a slow cinematic zoom, a spinner turns in the corner, and a soundtrack plays over the top.

## How to use

1. Open `index.html` in a browser.
2. Press **Start**. The slideshow begins and the music plays.
3. Press **Esc** to stop and return to the start page.

There is also a **Full screen** button on the start page. If your browser blocks it, press F11 (Windows) or Cmd+Ctrl+F (Mac).

If the images or music do not load when you double click the file, run a tiny local server instead:

```
python3 -m http.server
```

Then open http://localhost:8000 in your browser.

## Folder layout

```
index.html        the app (HTML, CSS and JavaScript in one file)
img/              the slideshow images (1.jpg to 9.jpg)
audio/            the soundtrack (soundtrack.mp3)
```

## Customizing

All the timing lives in the `CONFIG` block at the top of the script in `index.html`:

| Setting | What it does | Current |
| --- | --- | --- |
| `HOLD_MS` | Time between one slide starting and the next | 5000 |
| `FADE_MS` | Crossfade length | 1200 |
| `INTRO_FADE_MS` | Fade from black to the first image | 2000 |
| `ZOOM_FROM` / `ZOOM_TO` | Start and end zoom scale | 1.00 / 1.08 |
| `PAN_PX_PCT` | Sideways drift, as a percent | 1.2 |
| `SHUFFLE` | Random order each round | true |
| `LOOP` | Keep going after every image has shown | true |
| `AUDIO_SRC` | Path to the soundtrack | audio/soundtrack.mp3 |

### Adding images

1. Drop the new image into `img/`, for example `img/10.jpg`.
2. Add its path to the `IMAGES` list in `CONFIG`.

Every image shows once per round before the order reshuffles, and the same image never shows twice in a row.

## Notes

Private, just for fun. The artwork and soundtrack are not mine to share publicly, so keep this repo private.
