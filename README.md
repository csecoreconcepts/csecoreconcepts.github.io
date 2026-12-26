# CSE Concepts: the website

Live at https://csecoreconcepts.github.io

CSE Concepts is the site. Everything on it is content: courses, and inside them topics, and inside those lessons.
Courses are independent. Nothing on the site has a volume or module number.

## Update the site
Change any file here on GitHub and commit it to `main`. GitHub rebuilds the site and puts it online by itself,
usually within a couple of minutes. Follow it in the **Actions** tab: green means it is live. If something is broken, such as a link,
the build stops with a list of problems and the old site stays online.

To replace many files at once, upload a file named `site.zip` to the main page of the repository.
It is unpacked automatically. (It adds and replaces files; it does not delete any.)

To see it on your own computer: `python3 build.py`, then `python3 -m http.server -d dist` and open http://localhost:8000

## Change something
| You want to | Edit |
|---|---|
| a course: name, description, what you learn, order of topics | `content/cs/series.json`, `courses` |
| a path (goal) and its topics | `content/cs/series.json`, `paths` |
| text of a lesson | `content/cs/modules/NN.json` |
| lesson title or YouTube link | `content/cs/lessons.json` |
| practice questions | `content/cs/questions.json` |
| which simulation is in which lesson | `content/cs/sims.json` (`"name>section-id"` puts it inside a section) |
| a simulation | `src/static/sims/*.js` |
| a revision handbook | `content/cs/handbook/<course id>.json` |
| the drawing on a course card | `content/covers/<course id>.svg` |
| colours, themes and fonts | `src/static/site.css` |
| site name and planned courses | `content/site.json` |

The builder, `build.py`, needs only Python 3.8 or newer (tested on 3.11 and 3.13).

## Add a practice question
Add to the end of `content/cs/questions.json`:

    {"t": 5, "id": "x05-6", "q": "The question?", "o": ["right answer", "wrong", "wrong", "wrong"], "w": "Why, in one or two sentences."}

`t` is the topic number (`n` in series.json). The right answer comes first; the site shuffles them. For a "What does it print?" question
add `"code"` and `"lang"`. It appears in Practice, in the daily challenge, and in the best matching lesson; `"lesson": "v05-01"` chooses the lesson yourself.
Ask about a situation, a decision or an output. Never ask where something is covered.

## Change a revision handbook
Text changes in `content/cs/handbook/` go live with a normal commit. Two parts are made on a computer first:
- a formula: change its `tex`, then run `npm i katex` once and `node src/formulas.js`
- the PDFs: `python3 build.py`, `python3 src/handbook_pdf.py`, `python3 build.py`
Every lesson needs one line, and every outcome of the course needs one test in `prove`. The build tells you if one is missing.

## Show your YouTube videos
Open `content/cs/lessons.json`, find the lesson, and put the video address in `"youtube": ""`. A "Watch the video" button appears.

## Add a new course (for example Machine learning)
1. Copy the shape of `content/cs/` to `content/ml/`: `series.json`, `lessons.json`, `sims.json`, `questions.json`, `modules/01.json` and so on.
   One folder can hold one course or many. Course ids and slugs must be new.
2. In `content/site.json`, change the ml entry to `{"id": "ml", "status": "live"}`.
3. Put its pictures in `content/figures/` with names starting `ml-`, and its card drawing in `content/covers/`.
4. Give the course a colour in `site.css`: `[data-s=ml]{--s:light-dark(#3f6b12,#a9d46a)}`.
5. Commit. The course joins the shelf, the search, the paths and the practice games by itself.

Every topic file needs the sections "How to use this module", "One-page rule sheet", "Self-test" and
"Where this plugs into the series". These names are only labels for the builder; visitors never see them.
`<a href="@@M5@@">5</a>` becomes a link showing the name of topic 5.

## Checks
    node src/checksims.js          every simulation, with random input
    python3 src/check_pages.py     every page at phone and desktop size (needs playwright)
In the first one, "random fail" lines for route, subnet, float and base62 are expected: they are nonsense input, and the site shows a message for it.

## Good to know
- Old addresses (`/cs/...`) forward to the new ones.
- Lessons that were opened once can be read again offline.
- Progress, notes and display settings are saved in the visitor's browser. There are no accounts, and nothing is sent to you.
- "Edit and run" opens the program in Compiler Explorer (godbolt.org), a free outside service.
- Fonts (Literata, Source Sans 3, Lexend, Atkinson Hyperlegible, OpenDyslexic, JetBrains Mono: SIL Open Font License) and KaTeX (MIT) are included.
