# Text schwärzen Plus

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
- **テキストファイルの表示と検索：** 専用ウィンドウ、一致箇所を強調して数を表示
- **八つの言語**（de, en, fr, es, it, pt, ja, zh）

## PDF で安全な理由

文字の上に四角を描くと見た目は整いますが、下の文字は残り、選択もコピーもできます。このアプリは各ページを画像として書き直します。結果は検索できなくなります — それが安全の代償であり、意図したことです。

## 限界（率直に）

- 結果を一度見る必要は残ります。住所や番号のない氏名は確実には認識できません。
- Android 版はパソコン版のすべての道具をまだ備えていません。
- Android は 64 ビット端末（arm64）のみ対応です。32 ビット端末は対象外になりました。
- macOS 版は署名も公証も受けていません（開発者アカウントなし）— 初回起動は右クリック →「開く」。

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

## ソースとライセンス

ソース：https://github.com/Suilui1/text-schwaerzen-plus · ライセンス：[LICENSE](LICENSE) · ご意見：[issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)
