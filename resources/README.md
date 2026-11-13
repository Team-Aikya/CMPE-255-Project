# resources/ (READ-ONLY for agents)

Course/project material and raw inputs. Agents read from here and never write here; humans add files.
Generated output goes to the gitignored `data/` folder instead.

- Light files (PDFs, CSV, JSON, small images, notes) are committed.
- Heavy files (videos, archives, weights) are gitignored. Share them through the team drive and record where
  each one came from in `resources/SOURCES.md` (name, URL, license, which member uses it).

Status: nothing downloaded yet, but candidate datasets are researched in `SOURCES.md` (license, size, how to download). P1 downloads videos (P1-02, `scripts/fetch_resources.py`), P4 downloads disease images (P4-02). P1 keeps the "resource -> member" table in COMMON.md current.
