# AGENTS.md

## Agent skills

### Issue tracker

Issues live in this repo's GitHub Issues, driven via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical triage roles, one label string each (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Glaubensgrundlagen (deliverable + revision pipeline)

German and English sources live in `docs/revisions/revN.md` and
`revN.en.md`. Run `python tools/build_site.py` to regenerate the readers and
revision comparisons. Keep historic sources intact. See README.md for source
format, Scripture attribution and publication details.

### Domain docs

Single-context layout: `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
