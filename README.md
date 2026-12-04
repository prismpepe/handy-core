# Handy Core

Handy シリーズ（Handy Markdown Editor / Viewer など）の**共通部品**です。

エディタとビューアで、1 文字も違わずに複製されていた部分を、1 か所にまとめました。

使うアプリ: [Handy Diagram](https://github.com/prismpepe/handy-diagram)（ダイアログ・クリップボード・設定の保存）。

## 入れる

アプリのフォルダーの隣に置き、編集可能な形で入れます（アプリのソースからビルドするとき）。

```
git clone https://github.com/prismpepe/handy-core.git
pip install -e handy-core
```

Python 3.10 以上、Windows 向けです。

## 中身（第 1 段階）

| 場所 | 内容 |
| --- | --- |
| `handy_core/deck.py`・`web/deck.js`・`deck.css`・`deck_ui.js` | 発表（スライドショー）。窓・発表者ビュー・部分拡大・レーザー |
| `handy_core/printing.py`・`web/print.js` | 印刷・PDF 保存 |
| `handy_core/sanitize.py` | 描く前の HTML の無害化 |
| `handy_core/mdext.py`・`autolink.py`・`cjk_emphasis.py`・`highlight.py`・`mathtex.py` | Markdown の拡張・コードの色分け・数式 |
| `handy_core/foldersearch.py`・`filedrop.py`・`multiwin.py`・`shellreg.py` | フォルダー内検索・ドロップ・複数ウィンドウ・エクスプローラー連携 |
| `handy_core/dialogs.py`・`clipboard.py` | Windows のダイアログ（ファイル・フォルダー・保存先）とクリップボード |
| `handy_core/runtime.py` | 設定の保存（`Settings`）・窓の位置の記憶（`WindowKeeper`）・DPI の設定・外部リンク |

## 使い方（アプリ側）

```python
from handy_core import asset_path, runtime, deck, sanitize

settings = runtime.Settings("HandyDiagram")        # %APPDATA%\HandyDiagram\settings.json
runtime.set_dpi_mode()                             # ウィンドウを作る前に
```

画面の部品（`deck.js` など）は、`asset_path("deck.js")` で見つかります。
PyInstaller で固めるときは、`--collect-data handy_core` を付けます。

## 試験

```
python -m pytest -q
```

## 次の段階

- 第 2 段階: `ui.html` の共通部分（表示設定・このアプリについて・一覧・Mermaid/Vega/数式の描画・書き出し）と、`make_renderer`・`Api` の共通の土台
- エディタ・ビューアは、まだ、このパッケージを使っていません（新しいツールから先に使い、あとで移します）
