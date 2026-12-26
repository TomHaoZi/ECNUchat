"""Palette and spacing for the native settings page only."""

from src.gui.theme import Palette


def settings_style(p: Palette) -> str:
    muted = {"wechat": "#60696A", "telegram": "#A1B4C7"}.get(p.name, p.text_secondary)
    ink = {"wechat": "#087947", "telegram": "#79BFFF"}.get(p.name, p.accent)
    solid = {"wechat": "#078450", "telegram": "#236FBA"}.get(p.name, p.accent)
    canvas = "#F5F7F7" if p.name == "wechat" else p.bg_chat
    edge = "#E3E9E9" if p.name == "wechat" else p.border
    return f"""
    QFrame#preferences, QScrollArea#settingsScroll, QWidget#settingsCanvas {{
        background: {canvas}; border: none;
    }}
    QFrame#settingsNav {{
        background: {p.bg_side}; border: none; border-right: 1px solid {edge};
    }}
    QFrame#preferences[compact="true"] QFrame#settingsNav {{
        border-right: none; border-bottom: 1px solid {edge};
    }}
    QFrame#settingsCard {{
        background: {p.bg_card}; border: 1px solid {edge}; border-radius: 18px;
    }}
    QFrame#divider {{ background: {edge}; border: none; }}
    QLabel {{ background: transparent; color: {p.text}; font-size: 14px; }}
    QLabel#settingsTitle {{ font-weight: 700; font-size: 22px; }}
    QLabel#profileName {{ font-size: 19px; font-weight: 700; }}
    QLabel#field {{ font-size: 15px; font-weight: 600; }}
    QLabel#detail, QLabel#hint, QLabel#count {{ font-size: 13px; color: {muted}; }}
    QLabel#count {{ font-size: 12px; }}
    QLabel#issue {{ font-size: 13px; color: {p.danger_text}; }}
    QLabel#saved {{ font-size: 13px; color: {ink}; }}
    QLineEdit#nickname, QTextEdit#aboutMe {{
        background: {canvas}; color: {p.text}; border-radius: 10px;
        border: 1px solid {edge}; padding: 8px 11px; font-size: 15px;
    }}
    QLineEdit#nickname:focus, QTextEdit#aboutMe:focus {{
        background: {p.bg_card}; border: 1px solid {ink};
    }}
    QPushButton {{ padding: 0 10px; border-radius: 9px; font-size: 14px; color: {ink}; }}
    QPushButton:focus {{ border: 1px solid {ink}; }}
    QPushButton#navChoice {{
        text-align: left; padding: 0 14px; color: {p.text}; font-size: 15px;
    }}
    QPushButton#tabChoice {{ padding: 0 6px; color: {muted}; }}
    QPushButton#navChoice:hover, QPushButton#tabChoice:hover {{ background: {p.bg_hover}; }}
    QPushButton#navChoice:checked, QPushButton#tabChoice:checked {{
        color: {ink}; background: {p.accent_soft}; font-weight: 600;
    }}
    QPushButton#backSettings {{ padding: 0; border-radius: 16px; }}
    QPushButton#photoChoice {{ color: {ink}; background: {p.accent_soft}; font-weight: 600; }}
    QPushButton#photoChoice:hover {{ background: {p.bg_hover}; border: 1px solid {ink}; }}
    QPushButton#quiet {{ color: {muted}; }}
    QPushButton#quiet:hover {{ color: {p.text}; background: {p.bg_hover}; }}
    QPushButton#commit {{
        padding: 0 20px; color: white; background: {solid}; font-weight: 600;
    }}
    QPushButton#commit:hover {{ background: {p.accent_hover}; }}
    QPushButton#commit:disabled {{ color: {muted}; background: {edge}; }}
    QPushButton#scope {{ color: {muted}; font-size: 13px; padding: 0 4px; }}
    QPushButton#scope:checked {{ background: {p.accent_soft}; color: {ink}; font-weight: 600; }}
    QPushButton#checkVersion {{ font-size: 13px; padding: 0 6px; }}
    """
