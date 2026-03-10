# CSV入力マニュアル

この文書は、`psych-jjpa-citations` の入力 CSV を作る人向けの作業仕様です。目的は、順不同の文献データを `心理学研究` の引用文献リストへ安定して変換できるようにすることです。

## 1. 基本方針

- 文字コードは `UTF-8` を使う。
- 1行につき1文献とする。
- 1行目は必ずヘッダー行とする。
- セル内にカンマを含む場合は、CSV の通常ルールどおりダブルクォートで囲む。
- 著者や編者の複数値は `|` 区切りで入れる。
- 日本語文献は表示用の氏名と、並べ替え用の読みを分けて持つ。
- 日本語文献と外国語文献は最終出力で混在して並ぶため、姓のソートキーを揃えて持つ。
- 入力順は任意でよく、学生側でソートする必要はない。

## 2. 必須列

最低限、次の列は入力してください。

- `language`
- `entry_type`
- `year`
- `title`

加えて、通常は次も必要です。

- `authors`
- `container_title`: 雑誌論文や章の場合
- `publisher`: 単行本、報告書、学位論文、Web資料の多くで必要

## 3. 推奨ヘッダー一覧

推奨ヘッダーは次のとおりです。

| 列名 | 内容 | 例 |
|---|---|---|
| `language` | 文献言語。`ja` または `en` | `ja` |
| `entry_type` | 文献種別 | `article-journal` |
| `authors` | 著者一覧。`|` 区切り | `小林 哲郎|鈴木 花子` |
| `authors_sort` | 著者読みまたはソートキー。`|` 区切り | `kobayashi tetsuro|suzuki hanako` |
| `year` | 発行年 | `2024` |
| `title` | 文献タイトル | `政治的態度の形成` |
| `container_title` | 雑誌名、書名、サイト名など | `心理学研究` |
| `volume` | 巻 | `90` |
| `issue` | 号 | `4` |
| `pages` | ページ範囲 | `233-245` |
| `publisher` | 出版者 | `有斐閣` |
| `editors` | 編者一覧。`|` 区切り | `山田 太郎|佐藤 花子` |
| `editors_sort` | 編者読みまたはソートキー | `yamada taro|sato hanako` |
| `place` | 出版地。必要な場合のみ | `Tokyo` |
| `doi` | DOI 本体または DOI URL | `10.1037/xge0000000` |
| `url` | DOI がない場合の URL | `https://example.org/report` |

## 4. `language` のルール

- `ja`: 日本語文献
- `en`: 外国語文献

この skill では、`language` は表記ルールの切替に使います。出力時の並べ順は `language` では分けず、姓のアルファベット順で混在させます。英語以外の外国語文献も、現状は `en` 側に入れてください。

## 5. `entry_type` のルール

現在のスクリプトが安定して対応している値は次のとおりです。

- `article-journal`
- `book`
- `chapter`
- `report`
- `webpage`
- `thesis`

迷ったら次のように考えます。

- 雑誌論文は `article-journal`
- 単著書・共著書は `book`
- 編書中の章は `chapter`
- 官公庁報告書や研究所報告は `report`
- Webページのみの資料は `webpage`
- 修士論文・博士論文は `thesis`

## 6. 著者列の入力ルール

### 日本語文献

- `authors` には表示用の名前を `姓 名` 形式で入れる。
- 著者間は `|` で区切る。
- 例: `小林 哲郎|鈴木 花子`

### 外国語文献

- `authors` には `Family, Given Middle` 形式で入れる。
- 著者間は `|` で区切る。
- セル内にカンマがあるので、CSV では値全体をダブルクォートで囲む。
- 例: `"Smith, John A.|Taylor, Mary L."`

### 団体著者

- 団体名を1つの文字列としてそのまま入れる。
- 例: `日本心理学会`

## 7. `authors_sort` の入力ルール

この列は、日本語文献の並べ替え精度に直結します。

- 日本語著者がある場合は原則必須とする。
- 著者数に合わせて `authors` と同じ件数を `|` 区切りで入れる。
- 値はアルファベットの読みとする。
- 姓名の順で入れる。
- 長音や拗音は、読みの一貫性を優先して統一する。
- 外国語文献と混在ソートされるので、姓の先頭が安定する表記にする。

例:

- `小林 哲郎` -> `kobayashi tetsuro`
- `齊藤 慈子|笹川 智子` -> `saito yasuko|sasagawa tomoko`

外国語文献では省略可能ですが、入れるなら `surname given` など同一ルールで統一してください。

## 8. 編者列のルール

- `chapter` を使うときは `editors` をできるだけ入れる。
- 日本語なら `姓 名|姓 名`
- 外国語なら `"Jones, Peter A.|Miller, Anne R."`
- 日本語の並べ替えに使う必要がある場合だけ `editors_sort` も入れる。

## 9. DOI と URL のルール

- `doi` がある場合、出力では `doi` を優先する。
- `doi` には `10.xxxx/...` でも `https://doi.org/...` でもよい。
- `url` は `doi` がない文献に使う。
- DOI と URL の両方がある場合、通常は DOI だけ出力される。

## 10. 欠損時の扱い

- `issue` がない雑誌論文は空欄でよい。
- `pages` が不明な Web 資料や報告書は空欄でよい。
- 著者がいない資料は、当面はタイトル先頭による簡易処理になる。正式運用では団体名または責任表示を補うことを推奨する。
- 日本語文献で `authors_sort` が欠けると、厳密な五十音順にならない可能性がある。
- 並べ順は日本語・外国語で分割せず、全件をひとつのアルファベット順リストとして作る。

## 11. 入力例

```csv
language,entry_type,authors,authors_sort,year,title,container_title,volume,issue,pages,publisher,editors,editors_sort,place,doi,url
ja,article-journal,小林 哲郎,kobayashi tetsuro,2019,政治的態度の形成,心理学研究,90,4,233-245,,,,,10.4992/jjpsy.90.233,
ja,book,齊藤 慈子|笹川 智子,saito yasuko|sasagawa tomoko,2020,感情心理学の基礎,,,,,有斐閣,,,,,
en,article-journal,"Smith, John A.|Taylor, Mary L.","smith john|taylor mary",2021,Attention control in noisy settings,Journal of Experimental Psychology,47,2,110-128,,,,,10.1037/xge0000000,
en,chapter,"Brown, Lisa M.",brown lisa,2018,Decision making in groups,Handbook of Social Cognition,,,55-78,Springer,"Jones, Peter A.|Miller, Anne R.","jones peter|miller anne",,,
```

## 12. 作業者向けチェックリスト

- すべての行に `language` が入っているか
- すべての行に `entry_type` が入っているか
- 日本語文献に `authors_sort` が入っているか
- 外国語著者名セルがダブルクォートで囲まれているか
- DOI と URL の重複入力に不要な揺れがないか
- 編書中の章に `editors` と `container_title` があるか
- 行の並べ替えはせず、そのまま CSV UTF-8 で書き出してよいか

## 13. Excel から CSV を書き出す手順

- 学生には [reference_input_sheet.xlsx](../assets/reference_input_sheet.xlsx) の `入力シート` を配布する。
- 学生は行の順番を気にせず、1行に1文献ずつ入力する。
- 入力後、Excel の `名前を付けて保存` から `CSV UTF-8 (コンマ区切り) (*.csv)` を選ぶ。
- 書き出された CSV をそのまま `format_references.py` に渡せば、skill 側で正しい順序に整形する。
