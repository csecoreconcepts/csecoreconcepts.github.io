# Blueprint for CS: the website

`dist/` is the finished site. Upload that folder and it works. No server, database or paid service is needed.

## Put it online, and update it later
    bash deploy.sh
It builds the site, creates the repository `csecoreconcepts.github.io` if needed, and uploads. The address is https://csecoreconcepts.github.io.
The first time, your browser opens so that you can sign in to GitHub. Never paste a token anywhere.
With videos:  `STATE=/path/to/blueprint-for-cs/state.json bash deploy.sh`

Without the terminal: open app.netlify.com/drop and drag the `dist` folder onto the page. If the address changes, put it in
`content/site.json` as `base_url` and build again.

## Change something
| You want to | Edit |
|---|---|
| text of a lesson | `content/cs/modules/NN.json` |
| lesson title, quiz, or YouTube link | `content/cs/lessons.json` |
| goals and module order | `content/cs/series.json` |
| which simulation is in which lesson | `content/cs/sims.json` (`"name>section-id"` puts it inside a section) |
| a simulation | `src/static/sims/*.js` |
| colours and layout | `src/static/site.css` |

Then run `python3 build.py`. It needs only Python 3.8 or newer. It checks every link and stops with a list if something is broken.

## Show your YouTube videos
    python3 build.py --state /path/to/blueprint-for-cs/state.json
Lessons whose video is uploaded get a "Watch the video" button. Run it again whenever new videos are up.

## Add another series (for example Machine Learning)
1. Copy the shape of `content/cs/` to `content/ml/`: `series.json`, `lessons.json`, `sims.json`, `modules/01.json` and so on.
2. In `content/site.json`, change the ml entry to `{"id": "ml", "status": "live"}`.
3. Put its pictures in `content/figures/` with names starting `ml-`.
4. Give each new subject a colour in `site.css`: `[data-s=ml]{--s:light-dark(#3f6b12,#a9d46a)}`.
5. Run `python3 build.py`.

Every module file needs the sections "How to use this module", "One-page rule sheet", "Self-test" and
"Where this plugs into the series". Lesson ids must not repeat inside a series. `@@M5@@` in a link means module 5 of the same series.

## Checks
    node src/checksims.js          every simulation, with random input
    python3 src/check_pages.py     every page at phone and desktop size (needs playwright)
In the first one, "random fail" lines for route, subnet, float and base62 are expected: they are nonsense input, and the site shows a message for it.

## Good to know
- Lessons that were opened once can be read again offline.
- Progress and notes are saved in the visitor's browser. There are no accounts, and nothing is sent to you.
- "Edit and run" opens the program in Compiler Explorer (godbolt.org), a free outside service.
- Fonts (Literata, Source Sans 3, JetBrains Mono: SIL Open Font License) and KaTeX (MIT) are included.
