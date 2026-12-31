# Canadian Snowman Says: The Archive

An independent backup of every essay Stephen Gordon has published at
[CanadianSnowmanSays on Substack](https://canadiansnowmansays.substack.com),
live at **https://canadiansnowmansays.github.io/canadiansnowman-archive/**.

## How it stays up to date

Nothing needs doing by hand. Every day in the early afternoon (Toronto time),
`.github/workflows/publish.yml` runs `src/update.py --full` on GitHub's servers. It
saves new essays into `src/data/`, re-copies any essay revised on Substack, picks up
new series, then rebuilds the site and its full-text search and publishes it.

Substack usually refuses requests from GitHub's servers. When it does, the site stays as it
was, and the weekly Claude scheduled task (Sunday mornings) catches up. That task also
checks GitHub's work and refreshes the public ledgers. Every push to `main` rebuilds
the site too.

To force an update now, edits included: **Actions** tab → *Update and publish the archive* → **Run workflow**.

## What's where

| Path | What it is |
| --- | --- |
| `src/data/posts.json` | One record per essay: title, subtitle, date, Substack section, cover image |
| `src/data/posts/<number>.html` | The cleaned text of each essay (the actual backup) |
| `src/series.json` | Every series: name, short name, description, image, grouping, sort order |
| `src/series_overrides.json` | Optional hand corrections: `{"<essay number>": "Series Name"}`, or `"title:<start of title>"` for an essay not yet posted |
| `src/build.py` | Builds the site into `_site/` |
| `src/update.py` | Fetches new essays from Substack |
| `src/import_export.py` | One-time import from a Substack export zip |

Series come from the section each essay is filed under on Substack. Essays filed
under no section fall back to the May 2026 assignments, then the title prefix, then
*Essays & Dispatches*. Grouped sections (The Middle Kingdom, The Opera Cycle,
The AI Trials and Tribulations, The Bullies) are set with `"parent"` in `series.json`.

Photos are still served from Substack's image servers; the text, titles, dates and
series structure live here.

## Building locally

```
pip install beautifulsoup4
python src/build.py _site
npx -y pagefind@1.6.0 --site _site
python -m http.server -d _site
```
