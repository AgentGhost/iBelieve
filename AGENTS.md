# AGENTS.md

## Agent skills

### Issue tracker

Issues live in this repo's GitHub Issues, driven via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical triage roles, one label string each (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Glaubensgrundlagen (deliverable + revision pipeline)

`glaubensgrundlagen.html` is the main deliverable; `glaubensgrundlagen-diff.html`
is the reader-facing rev1→rev2 comparison. Source texts live in
`docs/revisions/revN.md` (plain text, one paragraph per blank line). When the
underlying text is revised: add `revN.md`, fetch any new bible passages with
`tools/fetch_new_verses.py`, reset the main HTML to plain-text state and re-run
`tools/insert_verses.py` (it wraps citing elements in the text-left/verses-right
`.block` grid and embeds SLT blockquotes — never run it twice in a row), then
regenerate the diff with `tools/build_diff.py`. Steps are documented in
`README.md`. Bible texts are SLT © Genfer Bibelgesellschaft (attribution in the
footer).

### Domain docs

Single-context layout: `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
