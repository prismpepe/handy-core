"""Handy シリーズの共通部品。

エディタ・ビューアで同一だった部分（発表・印刷・無害化・数式・コードの色分けなど）と、
アプリの土台（設定の保存・窓の位置の記憶・DPI の設定）をまとめたもの。
各アプリは、ビルドのときに、このパッケージを取り込む。
"""
import os

__version__ = "0.1.0"

WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")


def asset_path(name):
    """共通の画面部品（deck.js など）の場所。PyInstaller で固めても、同じ呼び方で見つかる（--collect-data handy_core）。"""
    return os.path.join(WEB_DIR, name)
