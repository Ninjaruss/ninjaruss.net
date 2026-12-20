# Site simplification plan

**Status** — Implemented locally. The December audit checked live routes, the sitemap, and the source. Vercel Web Analytics was unavailable, so the priorities used visible duplication, current content, and maintenance cost.

Keep the illustrated P4G homepage and let each destination do a distinct job. Preserve published prose, article URLs, and existing redirects during the first pass.

## Pass 1 — Remove machinery around existing work

| Area | Proposed change | Acceptance check |
| --- | --- | --- |
| Projects | Feature Utasync and L-file at the top of `/showcase`. Keep the hosted-site status visible for L-file. A smaller split-view implementation can be considered separately. | All six detail URLs still work. Utasync and L-file lead, and Marie remains linked directly from Videos. |
| Guestbook | Keep the homepage ticker. Put an explicit signing link before the scrolling messages, and link directly to the signing area. Label the two fields clearly and show what happens after posting. | The ticker and message anchors work. The signing link reaches the form, which accepts a name or nickname and a short public message. |
| Retired code and data | Removed the unused `social-links` registration and draft example, the sessions registration, and the old Cloudflare config. The 16 stream notes are in `archive/stream-sessions/`. Now and About read `_quests.md` and `_protagonist.md` from `src/data/`. | Now, About, and Shelf still render with the same source inputs. Vercel still builds. Archived Markdown remains recoverable. |

## Pass 2 — Simplify the entrances

| Area | Proposed change | Acceptance check |
| --- | --- | --- |
| About and Life archive | About draws from notes and Shelf write-ups. The public calendar, map, and people indexes now give way to a simple list when there are reviewed experiences to share. Existing record routes and the shared map package are still available. | About works at `/life`, its source links lead to the original work, and its contact and making anchors resolve. |
| Japanese journal | Make the existing homepage 日本語 link the entrance. Give the journal a visible link near the beginning of `/ja` and retire the separate homepage journal card. Keep `/japanese-journal`, its dated anchors, and its legacy alias. | Readers can find the journal from Home through `/ja`, and old journal links still land on the right page or entry. Check the smaller card arrangement at mobile and desktop widths. |
| Now | The existing author-written focus appears inline and the archive link follows the current piece. `/now`, the dated posts, and `/now/archive` remain available. | A visitor can find the current update and past updates. A shared dated link still shows the same publication. The focus has one public home. |
| Remember Rain | The author chose to separate only empty scenes. All entries with prose, including short ones, stay in reading order. Empty scenes join the binder behind Planning and keep their URLs and relative order. | A reader can start and continue through the draft without landing on an empty scene. Planning links still resolve. No change is needed to the Scrivener source or the exported prose. |

Keep Shelf, Writing, and Videos as distinct destinations. The Shelf's category filters, Writing's archive and RSS, and the direct YouTube entrance serve distinct purposes. Keep the homepage layout recognizable if the Japanese journal card comes out.

## One editorial experiment after the cleanup

1. **Japanese through singing.** Add one original Writing piece about a song or passage the author actually practiced. Show where recall broke, what repetition or listening changed, and what stayed difficult. Link the piece from the existing Japanese journal area on `/ja` and from Utasync. A podcast listening piece can use the same shape if the author has a stronger firsthand example. [Utasync background](../../src/content/showcase/utasync.md) · [October Now](../../src/content/now/2026-10.md)
2. **A short path through existing work.** Add three hand-selected links inside About's existing *Along the way* section or beneath a relevant Now entry. For example, *Coincidences* gives readers a concrete account, *A Gap in Hue* sits with the experience of reaching out, and *Uncertainty* shows how the author is thinking about acting and spending time with others. Choose the order by what each piece offers the reader. [Coincidences](../../src/content/now/2026-11.md) · [A Gap in Hue](../../src/content/notes/gap-poem.md) · [Uncertainty](../../src/content/now/2026-12.md)
3. **A piece about keeping memories.** If the author has something concrete to say about which sources help recover a feeling or decision, a short follow-up to *Memory Archive* could pair one public essay with a public video. Keep the experiment to a regular Writing entry based on public material. [Memory Archive](../../src/content/notes/memory-archive.md)

This pass uses the existing-work option through About’s links to Writing and Shelf. The two original pieces remain ideas for the author.

## Verification and handoff

- Locally, 209 tests passed, the production build completed, and Astro check reported zero errors or warnings. Browser checks covered widths from 320px to 1280px, keyboard navigation, the journal alias, and the planning entrance with scripting disabled.
- The build contains all 48 scene URLs. Previous and next links stay within the 17 scenes with prose, while the 31 empty scenes are listed under Planning.
- The shared map is still used by the sibling archive. Its vendored `life-map.mjs` already differs from the shared file. Resolve that sync separately if needed.
- After deployment, reopen the changed live routes, check redirects and the sitemap, and verify browser submission through the production guestbook protection.
