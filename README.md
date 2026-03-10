# psych-jjpa-citations

`心理学研究` 向けの引用文献リストを、順不同の CSV から整形して作る Codex skill です。

日本語文献と外国語文献を同一リスト内でアルファベット順に並べ、同一著者・同一年の文献には `a`, `b`, `c` を付与します。プレーンテキスト出力に加えて、Word でそのまま使いやすい `.docx` 出力にも対応しています。

## Features

- `心理学研究` の第3章ルールに沿った引用文献整形
- 日本語文献と外国語文献の混在ソート
- 同一著者・同一年文献への年次サフィックス付与
- `article-journal`, `book`, `chapter`, `report`, `webpage`, `thesis` をサポート
- `.txt` 出力では既定で `1文献 = 1行`
- `.docx` 出力では Word のぶら下げインデントを保持
- 学生配布用の Excel 入力シートを同梱
- Zotero 用 `CSL` を同梱

## Folder Layout

```text
psych-jjpa-citations/
  SKILL.md
  agents/openai.yaml
  scripts/
  references/
  assets/
```

## Requirements

- Python 3.10 以降
- `.docx` 出力を使う場合は `python-docx`

## Quick Start

### 1. Skill として使う

Codex でこのフォルダを開き、次のように呼び出します。

```text
$psych-jjpa-citations を使って、この CSV を心理学研究の引用文献リストに整形して
```

### 2. スクリプト単体で使う

#### テキスト出力

```powershell
python .\scripts\format_references.py `
  --input .\assets\reference_template.csv `
  --output .\references-formatted.txt
```

#### Word 出力

```powershell
python .\scripts\format_references.py `
  --input .\assets\reference_template.csv `
  --output .\references-formatted.docx
```

## Input CSV

推奨列:

- `language`
- `entry_type`
- `authors`
- `authors_sort`
- `year`
- `title`
- `container_title`
- `volume`
- `issue`
- `pages`
- `publisher`
- `editors`
- `editors_sort`
- `place`
- `doi`
- `url`

詳しい入力仕様は [references/csv-input-manual.md](references/csv-input-manual.md) を参照してください。

## Included Files

- ルール要約: [references/jjpa-rules.md](references/jjpa-rules.md)
- CSV 入力マニュアル: [references/csv-input-manual.md](references/csv-input-manual.md)
- 利用ガイド: [references/usage-installation.md](references/usage-installation.md)
- フォーマッタ: [scripts/format_references.py](scripts/format_references.py)
- サンプル CSV: [assets/reference_template.csv](assets/reference_template.csv)
- 学生用入力シート: [assets/reference_input_sheet.xlsx](assets/reference_input_sheet.xlsx)
- Zotero CSL: [assets/psych-jjpa-zotero.csl](assets/psych-jjpa-zotero.csl)

## Distribution

この skill はフォルダ単位で配布できます。GitHub で公開する場合は、このフォルダをそのままリポジトリ化するだけで使えます。

## License

このリポジトリは MIT License で配布します。詳細は [LICENSE](LICENSE) を参照してください。
