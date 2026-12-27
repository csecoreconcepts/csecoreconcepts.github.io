# Turn on accounts and the study partner

Everything is free to start. About 20 minutes. Never put a secret key in this repository; the only key that belongs here is the *publishable* one.

1. **Supabase project.** Sign up at supabase.com, create a project (region: Mumbai) and wait until it is ready.
2. **Database.** SQL Editor > paste all of `migrations/001_learning_assistant.sql` > Run.
3. **Functions.** Edge Functions > Deploy a new function > Via Editor. Make two, named exactly `ask` and `admin`, and paste `functions/ask/index.ts` and `functions/admin/index.ts`. In the settings of each, turn **off** "Verify JWT"; the code checks the login itself.
4. **AI keys.** Edge Functions > Secrets: add `GEMINI_API_KEY`, `GROQ_API_KEY` and, if you want it, `DEEPSEEK_API_KEY`. They are tried in that order. DeepSeek is paid from your balance there; leave it out to be sure that nothing costs money.
5. **Google sign in.** In console.cloud.google.com make a project, fill in Branding (home page and `privacy.html` of this site), then Clients > Create > Web application.
   JavaScript origin: `https://csecoreconcepts.github.io`. Redirect address: the one shown in Supabase under Authentication > Sign In / Providers > Google.
   Copy the client id and secret into that Supabase page and turn Google on. In Google, press **Publish app**, otherwise only test users can sign in.
6. **Addresses.** Supabase > Authentication > URL Configuration. Site URL: `https://csecoreconcepts.github.io`. Redirect URL: `https://csecoreconcepts.github.io/**`.
7. **Switch it on.** In `content/site.json` fill `assistant.url` (Project URL) and `assistant.key` (publishable key, starts with `sb_publishable_`). Commit.
8. **Make yourself the admin.** Sign in on the site once. Then in the SQL Editor:
   `update public.profiles set role='admin' where id=(select id from auth.users where email='YOUR EMAIL');`
9. **Load the lessons.** Open `/admin.html` on the site and press Update.

**Email and password sign in** needs a mail sender, because Supabase's own one only writes to your team. Make a free account at a mail service such as Brevo, enter it under Authentication > Emails > SMTP Settings, then set `email_login` to `true` in `content/site.json`.

Limits are secrets too: `USER_LIMIT` (30 questions a day for each student), `SITE_LIMIT` (600 a day for everybody), `MODELS` (which models, in order).

## Your own PDFs
`python3 tools/pdf_to_kb.py folder-of-pdfs/`, commit the files in `content/extra/`, then press Update on the admin page.
The lessons on the site are already included, so use this only for material that is not on the site.

## How it works
Browser > `ask` function: checks the login > counts the question > turns it into 384 numbers with gte-small inside Supabase > `find_chunks` joins meaning search and word search > the best passages and the question go to Gemini, then Groq, then DeepSeek > the answer streams back with links to the lessons.

| File | What it is |
|---|---|
| `src/static/account.js` | sign in, account page, progress on every device |
| `src/static/chat.js` | the chat panel, quizzes, revision plan |
| `src/static/admin.js` | admin page |
| `supabase/migrations/` | tables, access rules, search |
| `supabase/functions/ask` | the answer pipeline |
| `supabase/functions/admin` | loads lessons, deletes accounts |
| `tools/pdf_to_kb.py` | PDFs to passages |
| `dist/assets/kb.json` | the passages, made by `build.py` from the lessons |
