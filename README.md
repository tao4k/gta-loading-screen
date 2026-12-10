# GTA Loading Screen

A fun, GTA-style loading screen slideshow made for family. Illustrated scenes crossfade in random order with a slow cinematic zoom, a spinner turns in the corner, and a soundtrack plays over the top.

## Quick start

From this folder, run:

```
python3 serve.py
```

That pulls the latest files from GitHub, opens http://localhost:8000 in your browser, and keeps the app running. Press **Start** on the page. Press **Esc** to stop the show. Press **Ctrl+C** in Terminal to shut the server down.

Python 3 is the only thing you need. On a Mac, if it asks to install "command line developer tools", click Install and run the command again.

## Adding new images

1. Upload the image into the `img` folder on GitHub (open the folder, then Add file, then Upload files, then Commit changes).
2. Next time you run `python3 serve.py`, it pulls the new image and adds it to the slideshow. While it is running it also checks GitHub every 5 minutes, and a new image joins the next round of the show.

No code changes and no numbering needed. Use any file name you like, as long as it ends in `.jpg`, `.jpeg`, `.png` or `.webp`. Wide landscape images (16:9) look best, since other shapes get cropped to fill the screen. To remove an image, delete it from the `img` folder on GitHub.

## One time setup on a Mac

1. Install the GitHub command line tool and sign in:
   ```
   brew install gh
   gh auth login
   ```
   (No Homebrew? GitHub Desktop also works for cloning, but the auto update in `serve.py` may not be able to sign in. If it can't, it just uses the files you already have.)
2. Clone this repo:
   ```
   gh repo clone YOUR-USERNAME/gta-loading-screen
   ```
3. Run it:
   ```
   cd gta-loading-screen
   python3 serve.py
   ```

### Make it a one word command

Add this line to the end of the file `~/.zshrc`, changing the path if you cloned it somewhere else:

```
alias gta="cd ~/gta-loading-screen && python3 serve.py"
```

Open a new Terminal window and just type `gta`.

## Options

```
python3 serve.py --port 8080      use a different port
python3 serve.py --interval 1     check GitHub every 1 minute (0 = only at launch)
python3 serve.py --no-pull        never contact GitHub
python3 serve.py --no-open        do not open the browser automatically
```

## Folder layout

```
index.html        the app (HTML, CSS and JavaScript in one file)
serve.py          local launcher: pulls from GitHub, serves the app, lists the images
img/              the slideshow images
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

Every image shows once per round before the order reshuffles, and the same image never shows twice in a row.

The `IMAGES` list in `CONFIG` is only a backup. When the app runs through `serve.py` it uses whatever is actually in the `img` folder.

## Notes

Private, just for fun. The artwork and soundtrack are not mine to share publicly, so keep this repo private.
