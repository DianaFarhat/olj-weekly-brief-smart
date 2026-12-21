# weekly-report-smart

The Weekly Analytics Brief (OLJ + OT), smart version:
- countries and channel types compared with their last 52 weeks (range bar, percentile, trend), corrected in the
  internal / journalist editions, as reported in the raw edition;
- **Appendix 6 · What moved and why** (internal edition): real moves in channel types and the top 10 countries, what
  drove them (campaign / network / site → landing pages and sources), and returns to normal after a spike.

| File | What it is |
|---|---|
| `weekly_report.ipynb` | the brief (also runs in Colab) |
| `matomo_referrers_52w.ipynb` | OLJ's social networks and referring websites over the last 53 weeks, Matomo + GA4 (also runs in Colab) |
| `../.github/workflows/weekly-smart-brief.yml` | "Weekly brief (smart) v2", the only workflow: every Monday 07:17 Beirut (winter), or by hand. Two jobs side by side: the briefs, and the 53-week referrers pull |

Workflows have to live in the repo's top-level `.github/workflows` folder (GitHub ignores them anywhere else); they
point at this folder.

**Top 10 articles** come from **GA4** (web + app views by article ID), the same ranking the translations use.

**Secrets** (repo Settings → Secrets and variables → Actions): `CMS_API_KEY`, `MATOMO_TOKEN`, `GA4_SA_KEY`, and
`GEMINI_API_KEY` (free: [aistudio.google.com](https://aistudio.google.com) → Get API key) for automatic translations.

**Each week**: the workflow runs on Monday → Artifacts: the briefs, already translated by Gemini (★ notes + English
titles), and `olj-referrers-52w-<run>` (the referrers zip). Nothing to do by hand. **Fallback** (no `GEMINI_API_KEY`, or
the run log shows `✗ ERROR [Gemini]`): send `Claude_translations_<week>.txt` from the Artifacts on claude.ai, then run
"Weekly brief (smart) v2" again with Claude's whole answer in the "claude_answer" box.

The workflow shares its "one run at a time" group with the other weekly workflow: both write the same suspected-traffic log.
