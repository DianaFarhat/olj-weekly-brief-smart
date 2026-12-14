# weekly-report-smart

The Weekly Analytics Brief (OLJ + OT), smart version:
- countries and channel types compared with their last 52 weeks (range bar, percentile, trend), corrected in the
  internal / journalist editions, as reported in the raw edition;
- **Appendix 6 · What moved and why** (internal edition): real moves in channel types and the top 10 countries, what
  drove them (campaign / network / site → landing pages and sources), and returns to normal after a spike.

| File | What it is |
|---|---|
| `weekly_report.ipynb` | the brief (also runs in Colab) |
| `../.github/workflows/weekly-smart-brief.yml` | **Part 1**, "Weekly brief (smart)": every Monday 07:17 Beirut (winter), or by hand |
| `../.github/workflows/weekly-smart-translations.yml` | **Part 2**, "Weekly brief (smart): add translations": by hand, with Claude's answer |

Workflows have to live in the repo's top-level `.github/workflows` folder (GitHub ignores them anywhere else); they
point at this folder.

**Secrets** (repo Settings → Secrets and variables → Actions): `CMS_API_KEY`, `MATOMO_TOKEN`, `GA4_SA_KEY`.

**Each week**: part 1 runs on Monday → Artifacts: briefs + `Claude_translations_<week>.txt` → send it on claude.ai →
Actions → "Weekly brief (smart): add translations" → paste Claude's whole answer → translated briefs in that run's Artifacts.

Part 1 shares its "one run at a time" group with the other weekly workflow: both write the same suspected-traffic log.
