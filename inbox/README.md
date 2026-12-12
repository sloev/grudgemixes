# Research inbox

Put one YAML file per lead in `inbox/leads/`. This directory is excluded from the public Jekyll site. It is an intake queue, not a publication collection.

## Minimal schema
```yaml
id: lead-2026-0001
title: "Possible forgotten recording"
status: new
focus:
  - psychiatric-institution-music
source_urls:
  - "https://example.org/archive/item"
why_interesting: "The catalogue describes a music project inside an institution."
submitted_note: "Original wording/context from whoever found it."
created: "2026-12-12"
research_draft: ""
catalogue_number: ""
published_url: ""
```

Required: `id`, `title`, `status`, `source_urls`, `why_interesting`. Focus may be empty for unexpected discoveries.

## Lifecycle
`new → triage → researching → blocked / ready → published`; `rejected` is also allowed. Keep original URLs and notes even when rejected or published. Published leads record catalogue number and URL; rejected leads retain a reason.

- **new:** captured, not assessed.
- **triage:** duplicate, identity, eligibility and focus checks.
- **researching:** evidence gathering; working draft belongs in `scripts/research/`.
- **blocked:** evidence, access, rights, consent or provenance issue remains.
- **ready:** editorial research is complete; existing publication gates still apply.
- **published:** public catalogue number and URL recorded.
- **rejected:** unsuitable, duplicate, ineligible or unsupported; retain the reason.

The validator checks structure and focus references only. It does not prove claims, verify playback, grant image rights or establish consent. Never auto-publish an inbox lead. Follow `AGENTS.md` before moving anything into a public collection.
