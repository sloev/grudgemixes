# AGENTS — Spite Frequencies

Work directly on `main` only. Never create branches or pull requests, and never force-push. GitHub Pages builds from the root of `main` using its native Jekyll builder. Do not add a custom site generator or Actions deployment workflow.

## Content locations

- Recordings: `posts/_recordings/<NNN>-<slug>.md`
- Mixtapes: `posts/_mixtapes/<NNN>-<slug>.md`
- Assign one unique, incrementing, zero-padded catalogue number across both collections. Never renumber existing posts; new posts use the next unused number. Keep the original `slug` front-matter value unchanged for mixtape track references.
- Images: `media/`
- Templates: `_layouts/` and root listing pages.

Every document in the Jekyll collections is rendered, including documents marked `draft: true`. Draft is editorial metadata only; it does not prevent publication. Catalogue numbers are the stable visible identifiers; dates remain metadata, not identifiers.

## One-entry-per-artist rule

- Keep at most one recording post per named artist, band, group, or recording project. Do not create separate posts for different songs, sides, matrix numbers, releases, or sessions by the same act.
- When an artist has solo and group recordings under closely related identities, consolidate them into one artist entry unless there is a clear, sourced reason they are distinct acts.
- Put multiple recordings and their catalogue details inside that single post. Update mixtape track references to the surviving slug; never leave references to deleted posts.
- For anonymous or traditional performances, use one post per distinct archival recording event or documented collection, not one post per track.
- Before adding a post, search the existing catalogue for the artist's name, aliases, collaborators, and group affiliations.
- The pre-2000 check rejects identical normalized `who` billing lines in more than one recording post; this is a basic duplicate guard, not a substitute for alias research.

## Date eligibility (hard rule)

- Every recording featured anywhere in the catalogue must have been originally recorded no later than 31 December 1999. Release date alone is not sufficient when it differs from the recording date.
- Recording posts must state a sourced original recording year or range in `when`; uncertain or missing dates must be researched before inclusion.
- Every named performer, band, or project must have ceased performing or releasing as that act by 31 December 2000. Record the sourced final active year in `active_until`. For a genuinely anonymous, traditional, one-off, or archival field recording with no continuing named act, use a justified `act_status` value of `anonymous-traditional`, `one-off`, or `archival-field-recording`.
- Every post must explain its relevance to marginalised, unknown, or outsider music in `why_outsider`, and cite source URLs in `urls`. No generic mainstream catalogue entries. Every mixtape track must resolve to a recording post that passes the date, act-status, outsider-relevance, and source checks. Do not add post-1999 recordings, continuing acts, or undated material to new posts or track lists.
- `scripts/check_pre_2001.py` and `.github/workflows/pre-2001-check.yml` enforce these rules.

## Recording schema

Keep the established front matter field order: `type`, `title`, `slug`, `date`, `draft`, `summary`, `who`, `when`, `active_until`, `act_status`, `why_outsider`, `where`, `country`, `what`, `medium`, `tags`, `recording_url`, `recording_embed_url`, `recording_verified`, `urls`, `images`. Use double-quoted strings and YAML lists. Recording stories should be 80–200 words and factual claims should have sources in `urls`. Every recording post MUST have either `recording_url` set to a verified, recording-specific public listening page or direct audio/video stream for the exact recording discussed, or `recording_embed_url` set to a verified player embed URL for that exact recording. A generic page, catalogue, biography, or article does not count. A biography, article, search result, archive homepage, catalogue landing page, or page that merely mentions the recording does not qualify. Open the link and confirm that the recording itself can be played without misleading redirects. If a rights-holder or archive does not provide public playback, do not invent a link or substitute another performance: leave the post unpublished by removing it from the collection until access is secured. A `draft: true` flag does NOT hide a post on this site. Never upload copyrighted audio; link to or embed the rights-holder's own player. Re-check links periodically.

Allowed media: 78 rpm disc, wax cylinder, x-ray record, vinyl, cassette, reel-to-reel, radio, field recording, live performance, video, digital, or empty. Allowed tags: the-account, out-of-turn, made-anyway, unwanted, fighting-words, found.

## Mixtape schema

Use `type: collection`, then `title`, `slug`, `date`, `draft`, `description`, `tracks`, and `images`. Track slugs should refer to recording documents. Liner notes should be 100–250 words.

## Ethics and rights

- Never publish recordings of patients, prisoners, detainees, Indigenous or sacred material, minors, or private people unless consent from makers or their community is documented. Private speech (letters, calls, diaries, therapy) is never published.
- Never mock makers. Do not reproduce lyrics or long quotations; paraphrase and state uncertainty.
- Never upload copyrighted audio. Link to or embed the rights-holder's public player.
- Images are encouraged when they add historical, cultural, visual, or human context. There is no blanket ban on photographs or illustrations of people: portraits of artists, performers, inventors, composers, collectors, communities, and other historically relevant people are welcome.
- Prefer images of the actual performer, instrument, recording session, original sleeve/label, venue, or contemporary ephemera. If no direct image survives, use a clearly captioned contextual image rather than leaving the post visually empty.
- Do not require images to depict only objects, instruments, or places. A relevant portrait is often the best image, especially for obscure or forgotten people.
- Use public-domain, openly licensed, or otherwise permission-cleared images. Record the creator/photographer, source, licence or rights statement, and a useful caption. Link to the source record where possible; do not strip attribution or imply that a contextual image documents the exact recording.
- Do not use images where the source or rights are unclear merely to fill a gap. Respect privacy and cultural restrictions for living private individuals, vulnerable people, sacred materials, and communities; the existing consent and ethics rules still apply.
- Prefer under-represented regions and languages, women's voices, and local-language archives. Search beyond the most obvious English-language collections and do not reject a strong image just because it includes people.


## Public catalogue gate

- A recording is public only when \`draft: false\` and it has a recording-specific \`recording_url\` or an approved \`recording_embed_url\`.
- A mixtape is public only when \`draft: false\` and every slug in its \`tracks\` list resolves to a public recording.
- \`draft: true\` does not hide a Jekyll collection document by itself. The workflow \`scripts/sync_recording_publication.py\` writes the generated exclusion block in \`_config.yml\` so unfinished, unlistenable, or dependent mixtape entries stay out of the public build while remaining in the repository.
- Never edit the generated exclusion block manually. Clear the draft flag, add a playable recording URL/embed, manually test the exact recording, set `recording_verified: true`, and the workflow will re-include the entry automatically.
- The automated URL check is structural only. Before changing \`draft\` to false, open the destination and confirm that the exact recording plays. A biography, catalogue, article, archive homepage, or product listing without a player does not qualify.


## Article presentation and public-content rules
- When a post has no real image, use its deterministic generated cover at `media/placeholders/<post-filename>.svg`. Generate/update these with `python scripts/generate_placeholder_covers.py`; the GitHub Actions workflow commits generated assets. These covers are editorial placeholders, never historical photographs or evidence. Never add them to a post's `images` front matter or image-credit fields. A genuine sourced image always takes precedence.
- Every recording and mixtape detail page displays its stable catalogue identifier as **Item №X**.
- If an article has an existing image, place it at the top of the article, before the item number and headline. Preserve its caption, alt text, creator, source and licence.
- Keep the original jagged/torn top edge on every article page. It must not overlap or obscure the image, identifier, headline or text.
- TODO / To do sections and work-in-progress disclaimers are editorial material, not public article content. They may remain in source files, but must not appear in generated public HTML.
- Research recording history per article. Verify recording date separately from release date, and verify location, performers, personnel, label, catalogue number and recording circumstances where applicable. Cite reliable sources in `urls`; distinguish confirmed facts from inference and uncertainty. Never fill gaps with guesses.
- Do not publish a factual correction merely because it appears in a review or suggestion; independently check the source evidence first.

## Visual constitution — non-negotiable
- The masthead text is exactly **a catalog of refusal**: black on red, full page width. Do not rename, shrink into a badge, or replace it with a conventional logo. Do not add a subtitle, tagline or descriptive introduction to the header; the order is title, menu, then page content.
- Every individual recording and mixtape post retains its jagged/torn top edge. Do not smooth it away, replace it with rounded cards, or remove its pseudo-element/clip-path treatment.
- Extend the existing red/black/white and torn-paper language. Preserve the current red identity.
- Respect `prefers-reduced-motion`; keep controls keyboard accessible.
- Do not change the Jekyll/GitHub Pages architecture without explicit owner approval.

## Editorial radar
Read `EDITORIAL_RADAR.md` and `_data/editorial_radar.yml` before researching new material. Keep their stable focus IDs aligned. Current priorities:
- Music from psychiatric hospitals, asylums and other care institutions, with strict privacy, consent and non-sensationalism safeguards.
- Music made in prisons, detention, camps, exile and other forms of confinement.
- Music censored, banned, erased, smuggled or circulated against authority.
- Overlooked women, local-language archives and underrepresented musical geographies.
- Forgotten recording technologies, unusual instruments and early electronic/electromechanical music.
- Outsider, private-press, homemade and otherwise overlooked recordings.
Unexpected discoveries are welcome without a focus.

## Inbox and publication lifecycle
- Store one lead per `inbox/leads/<stable-id>.yml`; never put leads in public Jekyll collections.
- Valid statuses: `new`, `triage`, `researching`, `blocked`, `ready`, `published`, `rejected`.
- Keep original URLs and submitted notes. Published leads record catalogue number and public URL. Rejected leads retain a reason.
- Research drafts remain in `scripts/research/`; they are not public entries.
- Automation may validate, classify and prepare research, but must never bypass human exact-playback verification, eligibility, rights, consent or ethics gates. Do not auto-publish inbox leads.

## Full editorial posts
Where evidence supports them, recording entries may add `editorial_type`, `refuses`, `focus` (list of radar IDs), `research_status` (`verified`, `provisional`, `unresolved`), `image_alt`, `image_caption`, `image_creator`, `image_source`, `image_license`, `listening_notes` and `related` (recording slugs). Do not fabricate missing details or pad articles. Keep the existing image string format until all templates and automation are migrated. Contextual images must be captioned as contextual.
