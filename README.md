# Twelve Move Pattern Renumber

## 🤖 AI利用について：このプロジェクトはAIを使って作成しました...このREADMEまで！

**このプロジェクトのプログラムおよびドキュメントは、OpenAIのChatGPTを利用して作成・編集しています。** コードの設計・実装にはChatGPTを活用しました。仕様の提示、動作確認、修正指示、および成果物を採用する最終判断はプロジェクト作者が行っています。

## 日本語

「Twelve Move Pattern Renumber」は、12桁の数字列から十二手紋を生成するプログラムと、入力された紋を再現できる12桁の数字列を探索するプログラムです。

本プロジェクトは、深鳴 紋氏が制作した「十二手紋」ジェネレーターのルールをもとに、独自に実装した非公式の派生プロジェクトです。原作者による公式プロジェクトではありません。

### 原作品・作者

- 原作品「十二手紋」: <https://12move-pattern.cinnamon-studio.workers.dev/>
- 作者: 深鳴 紋
- X: <https://x.com/CSea2073>
- Website: <https://cinnamon.works/>

原作品のデザインおよび原作品に関する権利は、それぞれの権利者に帰属します。本リポジトリは原作品の公式な配布物ではありません。

### ファイル構成

```text
.
├── README.md
├── twelve_move_num_to_pattern.py
└── twelve_move_renumber.py
```

### 動作環境

- Python 3.10以降を推奨
- 標準ライブラリのみ使用（追加パッケージ不要）

### 1. 12桁の数字列から紋を生成する

`twelve_move_num_to_pattern.py` は、12桁の半角数字を受け取り、上下中央寄せ・左右対称化した9×9の紋を生成します。生成した紋は画面にも表示され、UTF-8のテキストファイルとして保存されます。

```bash
python3 twelve_move_num_to_pattern.py 815415200078
```

既定の出力先は `pattern.txt` です。

出力先を変更する場合は `-o` または `--output` を指定します。

```bash
python3 twelve_move_num_to_pattern.py 815415200078 -o my_pattern.txt
```

```bash
python3 twelve_move_num_to_pattern.py 815415200078 --output patterns/sample.txt
```

指定した出力先の親フォルダーは、あらかじめ作成してください。

### 2. 紋から12桁の数字列を逆探索する

`twelve_move_renumber.py` は、9×9の紋が保存されたテキストファイルを読み込み、その紋を生成できる12桁の数字列を探索します。

入力ファイルは、各行9文字・全9行で、使用できる文字は `.` と `#` です。また、中心列を軸に左右対称である必要があります。

```bash
python3 twelve_move_renumber.py pattern.txt
```

探索状態数の上限は、上下位置候補ごとに既定で5,000,000状態です。上限を変更する場合は `--node-limit` を指定します。

```bash
python3 twelve_move_renumber.py pattern.txt --node-limit 20000000
```

探索で見つかった数字列は順方向に再生成され、入力された9×9の紋と一致するか検証されます。探索上限に達した場合、解が存在しないとは限りません。

### 注意事項

- 実在するマイナンバー（自分や他人の個人番号）は入力しないでください。架空の12桁の数字列を使用してください。
- 本プロジェクトは原作者による公式プロジェクトではありません。
- 原作品の利用条件や権利については、原作品の作者・権利者に確認してください。

### ライセンス

このリポジトリには、原作品のコード・画像・素材の再配布許諾を意味するものではありません。原作品に関する権利は各権利者に帰属します。

本リポジトリ内の独自実装コードについては、現時点で個別のオープンソースライセンスを付与していません。利用・再配布条件を明確にしたい場合は、権利関係を確認したうえでライセンスを追加してください。

---

## English

## AI Disclosure

**This project’s source code and documentation were created and edited with the assistance of OpenAI’s ChatGPT.** ChatGPT was used for code design and implementation. The project maintainer provided the specifications, performed testing, directed revisions, and made the final decisions about the results.


**Twelve Move Pattern Renumber** contains a pattern generator that creates a Twelve Move Pattern from a 12-digit sequence, and a reverse solver that searches for a 12-digit sequence capable of reproducing a given pattern.

This is an unofficial, independently implemented derivative project based on the rules of the original **Twelve Move Pattern** generator created by Fukanaki Aya (深鳴 紋). It is not an official project of the original creator.

### Original Work and Creator

- Original work, “Twelve Move Pattern”: <https://12move-pattern.cinnamon-studio.workers.dev/>
- Creator: Fukanaki Aya (深鳴 紋)
- X: <https://x.com/CSea2073>
- Website: <https://cinnamon.works/>

The design and rights related to the original work remain with their respective rights holders. This repository is not an official distribution of the original work.

### Files

```text
.
├── README.md
├── twelve_move_num_to_pattern.py
└── twelve_move_renumber.py
```

### Requirements

- Python 3.10 or later recommended
- Python standard library only; no third-party packages required

### 1. Generate a pattern from a 12-digit sequence

`twelve_move_num_to_pattern.py` accepts exactly 12 ASCII digits and generates a vertically centered, horizontally symmetric 9×9 pattern. The pattern is printed to the terminal and saved as a UTF-8 text file.

```bash
python3 twelve_move_num_to_pattern.py 815415200078
```

The default output path is `pattern.txt`.

Use `-o` or `--output` to choose a different output path.

```bash
python3 twelve_move_num_to_pattern.py 815415200078 -o my_pattern.txt
```

```bash
python3 twelve_move_num_to_pattern.py 815415200078 --output patterns/sample.txt
```

The parent directory of the specified output path must already exist.

### 2. Search for a 12-digit sequence from a pattern

`twelve_move_renumber.py` reads a text file containing a 9×9 pattern and searches for a 12-digit sequence that generates it.

The input must contain exactly 9 rows of 9 characters. Only `.` and `#` are allowed, and the pattern must be horizontally symmetric around its center column.

```bash
python3 twelve_move_renumber.py pattern.txt
```

The default search-state limit is 5,000,000 states per vertical-position candidate. Use `--node-limit` to change it.

```bash
python3 twelve_move_renumber.py pattern.txt --node-limit 20000000
```

Every found sequence is run through the forward generator again and checked against the input 9×9 pattern. Reaching the search limit does not prove that no solution exists.

### Safety Notice

- Do not enter real My Number (Japan's Individual Number), whether your own or someone else's. Use fictional 12-digit sequences only.
- This is not an official project of the original creator.
- Contact the original creator or rights holders for questions about the original work's terms or rights.

### License

This repository does not imply permission to redistribute the original work's code, images, or assets. Rights related to the original work remain with their respective rights holders.

No separate open-source license has currently been applied to the independently implemented code in this repository. Add a license only after confirming the relevant rights and intended reuse terms.
