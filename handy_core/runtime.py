"""アプリの土台（設定の保存・窓の位置の記憶・DPI の設定・外部リンク）。

エディタ（mdeditor.py）とビューア（mdviewer.py）の双方に、同じ内容が書かれていたものを、1 か所にまとめた。
アプリごとに違う部分（設定を置くフォルダー名など）は、引数で受け取る。
"""
import ctypes
import json
import os
import webbrowser

from . import multiwin


def set_dpi_mode(env=None, setter=None, env_name="HANDY_MD_DPI"):
    """画面ごとの拡大率（Per-Monitor V2）に対応させる。ウィンドウを作る前に呼ぶ。戻り値は、選んだ方式（"permonitor" か "system"）。

    pywebview は、何も指定しないと、起動時に「システム DPI」で動かす。100% と 150% など、倍率の違う画面を並べると、倍率の違う画面で
    マウスの座標が、見えている位置とずれる。そのため、既定で、画面ごとの拡大率に対応させる。
    環境変数（既定は HANDY_MD_DPI）を system にすると、以前の動き（システム DPI）に戻せる。
    """
    mode = (os.environ.get(env_name, "") if env is None else env).strip().lower()
    if mode in ("system", "off", "0"):
        return "system"
    try:
        if setter is None:
            f = ctypes.windll.user32.SetProcessDpiAwarenessContext
            f.argtypes = [ctypes.c_void_p]
            setter = lambda v: f(ctypes.c_void_p(v))
        setter(-4)                       # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
    except Exception:
        pass
    return "permonitor"


class Settings:
    """設定（settings.json）の読み書き。置き場所は、%APPDATA%\\<app_dir>\\settings.json。"""

    def __init__(self, app_dir):
        self.app_dir = app_dir

    def path(self):
        return os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), self.app_dir, "settings.json")

    def load(self):
        try:
            with open(self.path(), encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def save(self, data):
        multiwin.write_json_atomic(self.path(), data)      # 複数のウィンドウが、同時に書いても、壊れない（一時ファイル→置き換え）


def open_external(url):
    """http・https・mailto だけを、既定のブラウザー（メール）で開く。それ以外（file: やスクリプト）は、何もしない。"""
    if isinstance(url, str) and url.startswith(("http://", "https://", "mailto:")):
        webbrowser.open(url)
        return True
    return False


class WindowKeeper:
    """ウィンドウの位置・大きさ・最大化を、閉じるときに保存する（次の起動で戻す）。

    高 DPI の画面では、作るときに渡す大きさと、あとから読み取る大きさの単位が
    違うことがあるので、表示できた時点で両者の比を測り、保存する値をそろえる
    （そろえないと、起動のたびにウィンドウが少しずつ大きくなる）。
    どこかで失敗しても、保存・復元をやめるだけで、アプリの動作には影響しない。
    """

    def __init__(self, window, width, height, maximize, settings, offset=(0, 0), placed=None):
        self.window = window
        self.width, self.height = width, height
        self.maximize = maximize
        self.settings = settings            # Settings（load / save を持つもの）
        self.offset = offset            # 他のウィンドウと重ならないよう、保存した位置からずらした分
        self.placed = placed            # ずらしたあとの、開いた位置 (x, y)
        self.ratio_w = self.ratio_h = 1.0
        self.measured = False

    def _bounds(self):
        """(左, 上, 幅, 高さ, 最大化か)。最小化中などで取れなければ None。"""
        native = getattr(self.window, "native", None)
        if native is None:
            w = self.window
            return (w.x, w.y, w.width, w.height, False)
        try:
            state = int(native.WindowState)              # 0 通常, 1 最小化, 2 最大化
        except Exception:
            state = {"Normal": 0, "Minimized": 1, "Maximized": 2}.get(str(native.WindowState), 0)
        if state == 1:
            return None
        if state == 2:                                   # 最大化の前の、元の位置と大きさを残す
            r = native.RestoreBounds
            return (r.X, r.Y, r.Width, r.Height, True)
        return (native.Left, native.Top, native.Width, native.Height, False)

    def on_loaded(self):
        if self.measured:
            return
        self.measured = True
        try:
            b = self._bounds()
            if b and not b[4]:
                rw, rh = b[2] / self.width, b[3] / self.height
                if 0.95 <= rw <= 3 and 0.95 <= rh <= 3:  # 画面に収まるよう削られた場合は使わない
                    self.ratio_w, self.ratio_h = rw, rh
        except Exception:
            pass
        if self.maximize:
            try:
                self.window.maximize()
            except Exception:
                pass

    def on_closing(self):
        try:
            b = self._bounds()
            if not b:
                return
            x, y, w, h, maximized = b
            # 開いたときの位置から動かしていなければ、ずらす前の位置を保存する（開くたびに、右下へ流れていかないように）
            if self.placed and abs(x - self.placed[0]) <= 2 and abs(y - self.placed[1]) <= 2:
                x, y = x - self.offset[0], y - self.offset[1]
            settings = self.settings.load()
            settings["window"] = {
                "x": int(x), "y": int(y),
                "width": int(round(w / self.ratio_w)), "height": int(round(h / self.ratio_h)),
                "maximized": bool(maximized)}
            self.settings.save(settings)
        except Exception:
            pass
