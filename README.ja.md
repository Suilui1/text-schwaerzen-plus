# Text schwärzen Plus

**公式リポジトリ。** これは Suilui1 による Text schwärzen Plus のオリジナルリポジトリです。
最新リリースは [v2.10.105（2026年12月17日）](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest)です。
他のコピーやフォークは古い場合があります。

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · 日本語 · [中文](README.zh.md)

画像・PDF・テキストファイルの**文字**を黒塗りします — Windows・Linux・macOS・Android で動作。
すべて端末内で行われます。ネットワークもアカウントも不要で、何も送信されません。
名前が示すとおり、黒塗りするのは画像の中の*文字*であり、画像そのものではありません。

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## ダウンロード

| システム | ファイル |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe`（インストーラー：スタートメニュー、ショートカット、アンインストール）またはインストール不要の `.zip` |
| macOS | `.pkg`（「Text schwärzen Plus.app」をインストール）、`.dmg`、`-macos-rechner.zip` |
| Linux | `.deb`、`.tar.gz`、`-linux-installer.tar.gz`（システムの Python を使用） |
| Android | `.apk` — Play ストアにはありません。初回のみ端末が許可を求めます |

**すべての版：** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — どのファイルも、四つのシステム共通の一つのビルド経路で作られます。

## できること

- **自動で狙う：** 住所、電話番号、IBAN、キー、見出し行、挨拶文、氏名、コード、顧客番号
- **すべて：** 認識したすべての行
- **語の選択：** 認識した語をチェックボックス付きの一覧で表示し、選んだ語を黒塗り — 画像ではその位置、PDF ではページごと
- **一括処理：** 複数のファイルを一度に — すべてに同じ強さ、ファイルごとの進捗
- **確認：** 黒塗りの後、「テキストは本当に消えたか？」で、読める文字が残っていないか報告
- **プレビュー：** 黒塗りの前に、どの種類がルールに当たるか表示 — 電話番号、税務番号、ドイツの付加価値税 ID を含む
- **開始画面：** 画像・PDF・テキストの三つのカード、「最近編集したファイル」でアプリ内で開く
- **情報：** 二つのリンク — GitHub のソースと julius-k.de
- **手で印を付ける：** 四角、ハイライト、下線、取り消し線、線、矢印、楕円、テキスト、スタンプ、ぼかし — 色と太さを選択でき、移動と取っ手での回転も可能
- **PDF 内の検索：** **すべての**ページで語を探し、見つかった箇所を黒塗り
- **検索可能な PDF（任意）：** 見えないテキスト層を追加 — 黒塗りした PDF も検索可能なままで、黒塗りした文字が戻ることはありません
- **テキストファイルの表示と検索：** 専用ウィンドウ、一致箇所を強調して数を表示
- **八つの言語**（de, en, fr, es, it, pt, ja, zh）
- **保存後：** 結果は元のファイルの隣に置かれます — **結果を開く**ボタンと、結果を確認するよう促す表示付き

## 他のツールとの比較

| 項目 | Text schwärzen Plus | Apple プレビュー | Acrobat Pro | 画像編集ソフト / オンライン |
|---|---|---|---|---|
| 価格とライセンス | 無料、MIT | 無料（macOS） | 月額 23.99 ユーロ | 多くは無料 |
| 自動検出 | OCR とルール：IBAN、住所、電話番号、コード | なし（手動のみ） | パターンによる検索と黒塗り | なし（手動のみ） |
| PDF や写真全体 | はい、チェックボックス付きの語一覧 | 手動のみ、ページごと | はい、OCR 付き | 文字認識なし |
| プレーンテキストファイル（.txt） | はい、専用ビューアー | いいえ | いいえ | いいえ |
| 安全性（PDF） | 高い：ページが画像になり、文字はコピーできない | 高い、ただし「リダクション」ツール使用時のみ | 高い：テキスト層が削除される | 低い：覆った文字が下に残ることが多い |
| 対応システム | Windows、Linux、macOS、Android | macOS のみ | Windows、macOS | ツールによる |

優れている点：OCR で語を見つけてチェックボックス付きの一覧にし、検索語を PDF 全体にわたって黒塗りでき、四つのシステムで動きます — サブスクリプションもアカウントもネットワークも要りません。他のほうが進んでいる点：プレビューと Acrobat は黒塗りした箇所だけを消すので、残りの文字は本物のテキストのままで、認識誤りなしに検索できます。ここではどのページも画像になります。希望すればアプリが認識結果から見えないテキスト層を補うので PDF は検索可能なままですが、その層には認識誤りが含まれることがあります。有料の Apple デベロッパーアカウントがなければ、macOS は初回起動時に警告を出します。

## PDF で安全な理由

文字の上に四角を描くと見た目は整いますが、下の文字は残り、選択もコピーもできます。このアプリは各ページを画像として書き直します。結果は標準では検索できなくなります — それが安全の代償であり、意図したことです。希望すればアプリは認識結果から見えないテキスト層を追加します。その場合 PDF は検索可能なままで、黒塗りした文字が戻ることはありません。

## 限界（率直に）

- 結果を一度見る必要は残ります。住所や番号のない氏名は確実には認識できません。
- Android 版はパソコン版のすべての道具をまだ備えていません。
- Android は 64 ビット端末（arm64）のみ対応です。32 ビット端末は対象外になりました。
- macOS 版は署名も公証も受けていません（開発者アカウントなし）— 初回起動は右クリック →「開く」。
- 検索可能な PDF は文字認識に依存します。安全な画像 PDF が標準のままです。

## ビルドと確認

```
pip install pillow pymupdf pytesseract
# さらに Tesseract とドイツ語の言語ファイル（deu.traineddata）
```
Windows 版と Linux 版は Tesseract を同梱しているので、何もインストールする必要はありません。
四つのシステム共通のビルド経路は一つ：`.github/workflows/bauen.yml`。

## どのように確認したか

どの確認も自分の名前を出し、失敗すれば止まります。印刷するだけの確認はありません。
- パソコン（macOS、Windows 10、Ubuntu 26.04）：十二の確認列がすべて緑 — すべてのボタン、すべてのダイアログ、全ページにわたる PDF 検索、検索付きテキスト表示、八言語、100/25/8/7 % での回転、配色、システム間でバイトも画素も一致する結果。
- Android：Galaxy S10（Android 16）とエミュレーターで機器テスト 14 件（UIAutomator）— すべて成功。

## 構成

| ファイル | 役割 |
|---|---|
| `textschwaerzen/erkennung.py` | Tesseract による文字認識、語ごとに位置も取得 |
| `textschwaerzen/regeln.py` | 何を黒塗りするか（住所、氏名、コード …） |
| `textschwaerzen/masken.py` | 四角を埋める |
| `textschwaerzen/pdf.py` | PDF のページを画像化して書き直す |
| `textschwaerzen/gui.py` | ウィンドウ：選択、語の一覧、枠、進捗、テキスト表示 |
| `textschwaerzen/editor.py` | マーキングエディター：ツール、ズーム、回転、検索 |
| `textschwaerzen/markieren.py` | 印と、それを画像に反映する仕組み |
| `textschwaerzen/textdatei.py` | テキストファイルを一行ずつ黒塗りする |
| `android/` | Android 版（Kotlin） |
| `.github/workflows/bauen.yml` | 四つのシステム共通の唯一のビルド経路 |

## コマンドライン（確認用）

```
python -m textschwaerzen --bild 写真.png --modus gezielt
python -m textschwaerzen --pdf 契約.pdf --modus alles
python -m textschwaerzen --text 議事録.txt --modus alles
```

結果は元のファイルの隣に置かれ、ドイツ語の画面では `<name>-bearbeitet.<ext>`、
英語の画面では `<name>-edited.<ext>` という名前になります。

## ソースとライセンス

ソース：https://github.com/Suilui1/text-schwaerzen-plus · ライセンス：[LICENSE](LICENSE) · ご意見：[issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## Obtainium で Android 版を導入

Android 版は各リリースに **APK** として添付されます。Google で配布したくない場合は
[Obtainium](https://github.com/ImranR98/Obtainium) を使ってください。GitHub のリリースを
読み取り、そこからアプリを更新する無料のアプリです。

1. **Obtainium** を一度インストールします（自身のリリースにある APK）。
2. Obtainium で **+** をタップし、このアドレスを貼り付けます：
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. **追加**をタップし、見つかった版をインストールします — 完了。

以後、Obtainium が新しい版を通知し、ダウンロードしてインストールします。アプリは
固定の鍵で署名されているので、アンインストールせずに更新できます。

**注意：** 端末に別の鍵で署名されたとても古いテスト版がまだ残っている場合は、
**一度だけ**削除する必要があります。Obtainium がインストール時にそのことを知らせます。
