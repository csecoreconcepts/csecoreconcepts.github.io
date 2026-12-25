# Blueprint for CS: the website

Live at https://csecoreconcepts.github.io

## Update the site
Change any file here on GitHub and commit it to `main`. GitHub rebuilds the site and puts it online by itself,
usually within a couple of minutes. Follow it in the **Actions** tab: green means it is live. If something is broken, such as a link,
the build stops with a list of problems and the old site stays online.

To replace many files at once, upload a file named `site.zip` to the main page of the repository.
It is unpacked automatically. (It adds and replaces files; it does not delete any.)

To see it on your own computer: `python3 build.py`, then open `dist/index.html`.

## Change something
| You want to | Edit |
|---|---|
| text of a lesson | `content/cs/modules/NN.json` |
| lesson title, quiz, or YouTube link | `content/cs/lessons.json` |
| goals and module order | `content/cs/series.json` |
| which simulation is in which lesson | `content/cs/sims.json` (`"name>section-id"` puts it inside a section) |
| a simulation | `src/static/sims/*.js` |
| colours and layout | `src/static/site.css` |

The builder, `build.py`, needs only Python 3.8 or newer.

## Show your YouTube videos
Open `content/cs/lessons.json`, find the lesson, and put the video address in `"youtube": ""`. A "Watch the video" button appears.

## Add another series (for example Machine Learning)
1. Copy the shape of `content/cs/` to `content/ml/`: `series.json`, `lessons.json`, `sims.json`, `modules/01.json` and so on.
2. In `content/site.json`, change the ml entry to `{"id": "ml", "status": "live"}`.
3. Put its pictures in `content/figures/` with names starting `ml-`.
4. Give each new subject a colour in `site.css`: `[data-s=ml]{--s:light-dark(#3f6b12,#a9d46a)}`.
5. Commit. The site rebuilds.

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
