"""handy_core.runtime（設定の保存・窓の位置の記憶・DPI・外部リンク）の試験。"""
import webbrowser

from handy_core import asset_path, runtime


def test_DPI_既定では画面ごとの拡大率に対応させ_systemで以前の動きに戻せる(monkeypatch):
    monkeypatch.delenv("HANDY_MD_DPI", raising=False)
    calls = []
    assert runtime.set_dpi_mode(setter=calls.append) == "permonitor" and calls == [-4]
    calls.clear()
    assert runtime.set_dpi_mode(env="system", setter=calls.append) == "system" and calls == []
    assert runtime.set_dpi_mode(env="pm", setter=calls.append) == "permonitor"


def test_DPI_設定に失敗しても起動は止まらない():
    def boom(v):
        raise OSError("x")
    assert runtime.set_dpi_mode(env="", setter=boom) == "permonitor"


def test_設定は_APPDATA_に書いて読み戻せ_壊れたファイルは空にする(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    s = runtime.Settings("HandyTest")
    assert s.load() == {}
    s.save({"a": 1, "名前": "値"})
    assert s.load() == {"a": 1, "名前": "値"}
    with open(s.path(), "w", encoding="utf-8") as f:
        f.write("{壊れた")
    assert s.load() == {}


def test_外部リンクは_http_https_mailto_だけ開く(monkeypatch):
    opened = []
    monkeypatch.setattr(webbrowser, "open", opened.append)
    assert runtime.open_external("https://example.com") is True
    assert runtime.open_external("mailto:a@example.com") is True
    for bad in ("file:///C:/Windows/notepad.exe", "javascript:alert(1)", "C:\\x.exe", None, 3):
        assert runtime.open_external(bad) is False
    assert opened == ["https://example.com", "mailto:a@example.com"]


class FakeWindow:
    x, y, width, height = 100, 50, 1200, 800
    native = None


def test_窓の位置と大きさを_閉じるときに保存する(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    s = runtime.Settings("HandyTest")
    k = runtime.WindowKeeper(FakeWindow(), 1200, 800, False, s)
    k.on_loaded()
    k.on_closing()
    assert s.load()["window"] == {"x": 100, "y": 50, "width": 1200, "height": 800, "maximized": False}


def test_ずらして開いた窓が動いていなければ_ずらす前の位置を保存する(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    s = runtime.Settings("HandyTest")
    k = runtime.WindowKeeper(FakeWindow(), 1200, 800, False, s, offset=(30, 30), placed=(100, 50))
    k.on_closing()
    assert (s.load()["window"]["x"], s.load()["window"]["y"]) == (70, 20)


def test_共通の画面部品が_パッケージの中から見つかる():
    import os
    for name in ("deck.js", "deck.css", "deck_ui.js", "print.js"):
        assert os.path.isfile(asset_path(name)), name


def test_保存先の種類に_mmd_と_svg_がある():
    from handy_core import dialogs
    for k in ("md", "pdf", "html", "json", "mmd", "svg", "tex"):
        label, pattern, ext, title = dialogs.SAVE_KINDS[k]
        assert pattern == "*." + ext
