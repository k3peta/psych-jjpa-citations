# 利用環境とインストールガイド

この文書は、`psych-jjpa-citations` をどこで使うか、どう配布するか、どう説明するかをまとめたものです。

## 1. まず何のための skill か

この skill は、`心理学研究` の引用文献ルールを再利用可能にするためのローカル skill です。主な成果物は次の4つです。

- 引用文献ルールの要約
- 入力 CSV の作業仕様
- CSV から整形済み引用文献リストを出すスクリプト
- Zotero 用 `CSL`
- 見本に近い hanging indent 付きの文献表出力
- 学生配布用の Excel 入力シート

## 2. どの環境を主対象に書くべきか

文書の主対象は `Codex` にするのが自然です。理由は、この skill 自体が Codex の skill 形式に沿っており、`SKILL.md` と `agents/openai.yaml` を持つためです。

推奨の書き分けは次のとおりです。

- `Codex`: 主対象として明記する
- `Claude Code` や `Antigravity` など他のコーディングエージェント: 参考的に触れる

書き方の目安:

- `Codex でそのまま使える`
- `他のエージェント環境でも、ローカルの instruction / prompt / skill フォルダを読ませられるなら流用しやすい`
- `ただし本 skill は Codex 形式で作成・検証している`

つまり、文書中で製品例を出すこと自体はよいですが、インストール手順まで具体的に書くのは `Codex` を中心にし、他環境は「移植先候補」として扱うのが安全です。

## 3. 想定利用環境

最低限必要な環境は次のとおりです。

- `Codex` が skill フォルダを読める環境
- `Python 3.10+` 程度で `scripts/format_references.py` を実行できる環境
- `UTF-8` の CSV を扱えるエディタ
- Zotero を使う場合は `CSL` を追加できる Zotero 環境

OS は `Windows`、`macOS`、`Linux` のいずれでも構いません。スクリプト自体は標準ライブラリのみで動きます。

## 4. Codex でのインストール方法

### 方法A: 既存ワークスペースに skill フォルダとして置く

1. `psych-jjpa-citations` フォルダをワークスペース配下へ置く
2. `SKILL.md`、`agents/openai.yaml`、`scripts/`、`references/`、`assets/` が揃っていることを確認する
3. Codex でそのワークスペースを開く
4. 必要なターンで `$psych-jjpa-citations` と明示するか、引用文献整形タスクとして呼び出す

### 方法B: 個人 skill ストアへ入れる

Codex 側で個人 skill ディレクトリを使う運用なら、その配下へ `psych-jjpa-citations` フォルダごとコピーします。配置先は環境設定に依存しますが、重要なのは次の構造を保つことです。

```text
psych-jjpa-citations/
  SKILL.md
  agents/openai.yaml
  scripts/format_references.py
  scripts/create_student_workbook.py
  references/jjpa-rules.md
  references/csv-input-manual.md
  references/usage-installation.md
  assets/reference_template.csv
  assets/reference_input_sheet.xlsx
  assets/psych-jjpa-zotero.csl
```

## 5. Codex での使い方

### ルール確認だけしたい場合

`$psych-jjpa-citations を使って、心理学研究の引用文献ルールを確認して`

### CSV から文献リストを作りたい場合

`$psych-jjpa-citations を使って、この CSV を心理学研究の引用文献リストに整形して`

### 学生配布用テンプレートを使いたい場合

`$psych-jjpa-citations の Excel 入力シートを使って、学生提出用の CSV テンプレートを案内して`

### Zotero 用ファイルが欲しい場合

`$psych-jjpa-citations の Zotero 用 CSL を出して`

## 6. スクリプト単体での使い方

PowerShell 例:

```powershell
python .\psych-jjpa-citations\scripts\format_references.py `
  --input .\references.csv `
  --output .\references-formatted.txt
```

出力はプレーンテキストで、既定では `引用文献` 見出しを付け、各文献は `1行に1件` の形で出ます。必要なら `--wrap-width` で折り返し幅を指定できます。LaTeX や Word に貼る前提の下処理として使えます。

Word でぶら下げインデント込みの出力が欲しい場合:

```powershell
python .\psych-jjpa-citations\scripts\format_references.py `
  --input .\references.csv `
  --output .\references-formatted.docx
```

この場合は `.docx` が作成され、各文献が Word の段落として入り、2行目以降が下がる hanging indent を保てます。

タイトルを消したい場合:

```powershell
python .\psych-jjpa-citations\scripts\format_references.py `
  --input .\references.csv `
  --output .\references-formatted.txt `
  --no-title
```

学生に渡すときは、まず [reference_input_sheet.xlsx](../assets/reference_input_sheet.xlsx) を配布し、Excel から `CSV UTF-8` で保存させる運用を推奨します。行順は未整列のままで問題ありません。

## 7. Zotero での導入方法

1. [psych-jjpa-zotero.csl](../assets/psych-jjpa-zotero.csl) を保存する
2. Zotero のスタイル管理画面を開く
3. `CSL` ファイルを追加する
4. 文献表スタイルとして選ぶ

この `CSL` は `心理学研究` に寄せた近似スタイルです。日本語文献の厳密な五十音順や一部の細かな例外処理は、Zotero 単体より CSV 整形スクリプトのほうが再現しやすいです。

## 8. Claude Code や Antigravity についての書き方

文書に含めるなら、次のような表現が無難です。

- `本 skill は Codex 形式で作成しています`
- `Claude Code や Antigravity など、ローカルの指示ファイルや補助スクリプトを参照できる環境では、SKILL.md・references・scripts を流用できます`
- `ただし、agents/openai.yaml など Codex 固有のメタデータは、そのままでは他環境で使われない場合があります`

避けたほうがよい書き方:

- `Claude Code で公式に使える`
- `Antigravity にそのままインストールできる`

この skill ではそこまで検証していないためです。

## 9. 配布時の説明テンプレート

短い説明文の例:

`psych-jjpa-citations は、心理学研究の引用文献ルールに合わせて、順不同の CSV から整形済み文献表を作る Codex 向け skill です。Zotero 用 CSL も同梱しています。`

少し長い説明文の例:

`psych-jjpa-citations は、心理学研究の投稿規程に基づく引用文献整形用 skill です。日本語文献と外国語文献の並べ替え、同著者同年の a/b/c 付与、主要文献種別の整形、Zotero 用 CSL の配布をまとめて扱えます。Codex での利用を主対象とし、他のエージェント環境では参考実装として流用できます。`
