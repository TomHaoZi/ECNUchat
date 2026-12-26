"""本页的样式跟随桌面端主题，限定在时间线内部。"""

from src.gui.theme import Palette


def timeline_style(p: Palette) -> str:
    ink = "#0F1419" if p.light else p.text
    link = "#087947" if p.name == "wechat" else p.accent
    muted = "#536471" if p.light else p.text_secondary
    edge = "#E6ECF0" if p.light else p.border
    wash = "#F5F8FA" if p.light else p.bg_input
    return f"""
    QFrame#timeline, QFrame#profile, QFrame#momentColumn {{ background: {p.bg_card}; }}
    QFrame#momentColumn {{ border-left: 1px solid {edge}; border-right: 1px solid {edge}; }}
    QFrame#profile {{ border: 1px solid {edge}; border-radius: 18px; }}
    QFrame#portrait {{ background: {p.bg_card}; border-radius: 31px; }}
    QFrame#post, QFrame#feedHeader, QFrame#editor {{ border: none; border-bottom: 1px solid {edge}; }}
    QFrame#rule {{ background: {edge}; border: none; }}
    QLabel {{ color: {ink}; font-size: 15px; }}
    QLabel#headline {{ font-size: 21px; font-weight: 700; }}
    QLabel#bold {{ font-size: 16px; font-weight: 700; }}
    QLabel#meta, QLabel#note {{ color: {muted}; font-size: 13px; }}
    QLabel#reply {{ font-size: 14px; }}
    QLabel#note {{ font-size: 12px; }}
    QLabel#warning {{ color: {p.danger}; font-size: 13px; }}
    QTextEdit#postText, QTextEdit#postText:focus {{
        background: transparent; font-size: 18px; padding: 0; color: {ink}; border: none;
    }}
    QLineEdit, QLineEdit:focus {{
        color: {ink}; background: {wash}; border: 1px solid transparent;
        border-radius: 18px; font-size: 14px; padding: 0 12px; min-height: 34px;
    }}
    QLineEdit:focus {{ border-color: {p.accent}; background: {p.bg_card}; }}
    QPushButton {{
        color: {muted}; background: transparent; font-size: 14px;
        border: none; border-radius: 15px; padding: 0 8px;
    }}
    QPushButton:hover {{ background: {p.bg_hover}; color: {p.accent}; }}
    QPushButton:focus {{ border: 1px solid {p.accent}; }}
    QPushButton#tab {{ font-size: 15px; border-radius: 0; font-weight: 500; }}
    QPushButton#tab:checked {{ color: {ink}; font-weight: 700; }}
    QPushButton#action, QPushButton#chooseScope, QPushButton#pickSticker {{
        color: {link}; font-size: 13px; font-weight: 600;
    }}
    QPushButton#chooseScope {{ padding-right: 21px; }}
    QPushButton#pickSticker {{ padding: 0 15px; }}
    QPushButton#action:hover, QPushButton#action:checked, QPushButton#chooseScope:hover,
    QPushButton#pickSticker:hover {{ background: {p.accent_soft}; }}
    QPushButton#action:disabled {{ color: {p.text_tertiary}; }}
    QFrame#emojiTray {{ background: {wash}; border-radius: 12px; }}
    QFrame#emojiGrid {{ background: transparent; border: none; }}
    QLabel#momentBody, QLabel#reply, QTextEdit#postText, QLineEdit {{
        font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans SC",
                     "Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji", sans-serif;
    }}
    QPushButton#liked {{ color: #F43F78; }}
    QPushButton#publish {{
        color: {p.accent_text}; background: {p.accent}; border-radius: 17px;
        font-size: 15px; font-weight: 700; padding: 0 16px;
    }}
    QPushButton#publish:hover {{ background: {p.accent_hover}; }}
    QPushButton#publish:disabled {{ background: {p.accent_soft}; color: {p.accent}; }}
    QPushButton#outline {{
        color: {ink}; border: 1px solid {p.border}; border-radius: 16px;
        padding: 0 14px; font-weight: 600; font-size: 13px;
    }}
    QPushButton#remove {{ background: rgba(0, 0, 0, 160); border-radius: 13px; padding: 0; }}
    QPushButton#remove:hover {{ background: rgba(0, 0, 0, 210); }}
    QPushButton#thumbnail {{ padding: 0; border-radius: 9px; }}
    QPushButton#thumbnail:hover {{ border: 2px solid {p.accent}; }}
    QScrollArea, QScrollArea > QWidget > QWidget {{ background: {p.bg_card}; border: none; }}
    """
