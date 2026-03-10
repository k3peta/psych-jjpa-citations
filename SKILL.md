---
name: psych-jjpa-citations
description: Create and sort reference lists for submissions to 心理学研究 from unordered CSV data, using the journal's Chapter 3 reference rules. Use when you need to turn mixed Japanese/foreign references into a correctly ordered bibliography, or when you need a Zotero CSL style for the same journal.
---

# Psych Jjpa Citations

## Overview

Use this skill when the task is to build a `心理学研究` reference list from tabular data rather than by hand. It bundles a small formatter for unordered CSV files, a concise rule summary based on the journal manual, a sample CSV template, and a Zotero `CSL` file.

## Quick Start

1. Read [references/jjpa-rules.md](references/jjpa-rules.md) if the request depends on exact ordering or punctuation.
2. Read [references/csv-input-manual.md](references/csv-input-manual.md) before accepting or generating CSV input.
3. Run `scripts/format_references.py` to produce the bibliography text or a Word document.
4. If the user needs installation or environment guidance, use [references/usage-installation.md](references/usage-installation.md).
5. If the user needs Zotero output, provide `assets/psych-jjpa-zotero.csl`.

Example:

```powershell
python .\psych-jjpa-citations\scripts\format_references.py `
  --input .\references.csv `
  --output .\references-formatted.txt
```

Default output includes the heading `引用文献` and hanging indentation so the bibliography looks close to the journal examples.
Plain-text output now keeps each reference on a single line by default, and `.docx` output preserves hanging indents in Word.

For classroom use, prefer the bundled Excel input workbook and have students export `CSV UTF-8` without sorting the rows.

## Supported CSV Schema

The formatter is intentionally small and deterministic. Prefer these columns:

- `language`: `ja` or `en`
- `entry_type`: `article-journal`, `book`, `chapter`, `report`, `webpage`, `thesis`
- `authors`: author list separated by `|`
- `authors_sort`: optional sort keys separated by `|`; strongly recommended for Japanese names
- `year`
- `title`
- `container_title`: journal title, edited book title, report series name, or site name
- `volume`
- `issue`
- `pages`
- `publisher`
- `editors`
- `editors_sort`
- `place`
- `doi`
- `url`

Author field conventions:

- Japanese entries: `姓 名|姓 名|...`
- Foreign entries: `Family, Given Middle|Family, Given|...`
- Corporate authors are allowed as a single name string.

For Japanese sorting, require `authors_sort` if the visible author names are written in Japanese script. The expected form is alphabetic yomigana such as `kobayashi tetsuro|suzuki hanako`. Full input rules and examples live in [references/csv-input-manual.md](references/csv-input-manual.md).

## What The Script Does

- Sorts all entries in one mixed list by the first author family-name key.
- Uses `authors_sort` for Japanese entries so they can be interfiled alphabetically with foreign-language entries.
- Sorts foreign entries alphabetically by author surname.
- Sorts works by the same author by year ascending.
- Adds `a`, `b`, `c` year suffixes when the same author has multiple works in the same year.
- Formats common entry types into journal-style bibliography strings.
- Writes a bibliography block with the `引用文献` heading by default.
- Keeps plain-text entries on one line unless `--wrap-width` is explicitly set.
- Writes Word `.docx` output with hanging indents when the output path ends in `.docx`.

## Workflow Notes

- If the CSV already contains normalized metadata, use the script directly.
- If the CSV is missing `authors_sort` for Japanese authors, derive it before formatting or ask for it only if there is no safe local source.
- When a row cannot be formatted cleanly, patch the row data first instead of hard-coding exceptions into the skill.
- If the request is only for rule checking, do not run the script; use [references/jjpa-rules.md](references/jjpa-rules.md).

## Resources

- Rule summary: [references/jjpa-rules.md](references/jjpa-rules.md)
- CSV input manual: [references/csv-input-manual.md](references/csv-input-manual.md)
- Usage and installation guide: [references/usage-installation.md](references/usage-installation.md)
- Formatter: [scripts/format_references.py](scripts/format_references.py)
- Sample input: [assets/reference_template.csv](assets/reference_template.csv)
- Student input workbook: [assets/reference_input_sheet.xlsx](assets/reference_input_sheet.xlsx)
- Zotero style: [assets/psych-jjpa-zotero.csl](assets/psych-jjpa-zotero.csl)
