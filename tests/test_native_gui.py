"""Exercise registration, unlocking and the extra-account flow in real Qt widgets."""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from PySide6.QtWidgets import QApplication
from src.desktop_profile import Endpoint, Profiles
from src.device import device_id
from src.gui.login_dialog import LoginDialog
from src.native_service import initialize


def test_native_login_has_no_web_entry_or_prefilled_credentials(tmp_path):
    app = QApplication.instance() or QApplication([])
    ep = Endpoint.read(initialize(tmp_path / "server", "127.0.0.1", 443))
    key = Ed25519PrivateKey.generate()
    profiles = Profiles(tmp_path / "accounts", ep, device_id(key))
    login = LoginDialog(profiles, key)
    requests = []
    login.connectRequested.connect(requests.append)
    login.show()
    app.processEvents()
    assert not login.username.text() and not login.password.text()
    assert login.username.isVisible()
    assert login.confirm.isVisible() and not login.code.isVisible()
    login.username.setText("../other")
    login.password.setText("correct horse battery")
    login.confirm.setText(login.password.text())
    login.connect_button.click()
    assert not requests
    login.username.setText("alice")
    login.confirm.setText("mistyped")
    login.connect_button.click()
    assert not requests
    login.confirm.setText(login.password.text())
    login.connect_button.click()
    assert len(requests) == 1
    config = requests[0]
    assert config.username == "alice" and config.uri == "wss://127.0.0.1:443"
    assert not config.extra_code and config.db_path == str(profiles.db("alice"))
    assert "correct horse battery" not in repr(config)
    assert not any("QtWebEngine" in mod for mod in sys.modules)
    login.reject()
    profiles.remember("alice")

    login = LoginDialog(profiles, key)
    login.connectRequested.connect(requests.append)
    login.show()
    app.processEvents()
    assert not login.username.isVisible() and not login.code.isVisible()
    assert login.accounts.currentText() == "alice"
    assert not login.confirm.isVisible()
    login.add_account.click()
    assert login.username.isVisible() and login.code.isVisible()
    login.username.setText("newuser")
    login.password.setText("new user password")
    login.confirm.setText(login.password.text())
    login.connect_button.click()
    assert len(requests) == 1
    login.code.setText("ABCD-EFGH-IJKL-MNOP-QRST-UVWX")
    login.connect_button.click()
    assert requests[-1].extra_code == "ABCDEFGHIJKLMNOPQRSTUVWX"
    assert requests[-1].username == "newuser"
    assert "ABCDEFGHIJKLMNOPQRSTUVWX" not in repr(requests[-1])
    assert not login.password.text() and not login.code.text()
    login.reject()
    profiles.remember("newuser")
    login = LoginDialog(profiles, key)
    assert login.accounts.count() == 2
    assert {login.accounts.itemText(i) for i in range(2)} == {"alice", "newuser"}
    login.reject()


def test_disconnected_installer_requires_trusted_profile(tmp_path):
    app = QApplication.instance() or QApplication([])
    dialog = LoginDialog()
    dialog.show()
    app.processEvents()
    assert dialog.import_service.isVisible()
    assert not dialog.connect_button.isEnabled()
    dialog.reject()


def test_desktop_and_narrow_layout(tmp_path):
    app = QApplication.instance() or QApplication([])
    ep = Endpoint.read(initialize(tmp_path / "server", "127.0.0.1", 443))
    key = Ed25519PrivateKey.generate()
    profiles = Profiles(tmp_path / "accounts", ep, device_id(key))
    profiles.remember("existing")
    dialog = LoginDialog(profiles, key)
    dialog.resize(1024, 650)
    dialog.show()
    app.processEvents()
    assert dialog.illustration.isVisible() and not dialog.illustration.art.isNull()
    assert dialog.password.width() == 320
    dialog.add_account.click()
    dialog.resize(400, 600)
    app.processEvents()
    assert not dialog.illustration.isVisible() and dialog.code.isVisible()
    assert dialog.width() <= 400 and dialog.height() <= 600
    assert dialog.status.mapTo(dialog, dialog.status.rect().bottomRight()).y() < dialog.height()
    dialog.close()

    from tests.test_gui import FakeWorker, snapshot
    from src.gui.main_window import MainWindow
    worker = FakeWorker()
    window = MainWindow(worker, dict(snapshot(), theme="telegram_light"))
    window.resize(1200, 780)
    window.show()
    app.processEvents()
    assert window.rail.isVisible() and window.sidebar.width() == 300
    window.rail_buttons[1].click()
    assert window.page_contacts.isVisible()
    window.rail_buttons[0].click()
    window.open_conversation("dm:bob")
    assert window.info_button.isVisible()
    assert "AAAA BBBB" in window.info_button.toolTip()
    assert "AAAA BBBB" not in window.chat_subtitle.text()
    window.resize(440, 620)
    app.processEvents()
    assert not window.rail.isVisible() and window.chat.isVisible()
    window._back()
    app.processEvents()
    assert window.sidebar.isVisible() and window.menu_button.isVisible()
    window.close()


def test_science_building_fits_login_and_keeps_both_towers_in_view():
    from PySide6.QtCore import QRectF

    app = QApplication.instance() or QApplication([])
    dialog = LoginDialog()
    dialog.resize(984, 626)
    dialog.show()
    app.processEvents()
    campus = dialog.illustration
    art = campus.art
    assert not art.isNull() and art.width() >= 984 and art.height() >= 1252
    # Both towers, including their roofs and the podium, in the original artwork.
    towers = QRectF(.30 * art.width(), .32 * art.height(), .48 * art.width(), .32 * art.height())
    plane = QRectF(.835 * art.width(), .17 * art.height(), .08 * art.width(), .04 * art.height())
    for width, height in [(984, 626), (760, 650), (760, 680), (760, 850), (760, 979),
                          (760, 980), (760, 1120), (1600, 640), (420, 900), (400, 840), (984, 626)]:
        dialog.resize(width, height)
        app.processEvents()
        assert campus.isVisible() and not dialog.brand.isVisible()
        source = campus.source_rect()
        assert QRectF(art.rect()).contains(source) and source.contains(towers)
        assert source.contains(plane) or not source.intersects(plane)
        assert abs(source.width() / source.height() - campus.width() / campus.height()) < 1e-5
        button = dialog.import_service
        assert button.isVisible() and not campus.geometry().intersects(
            button.rect().translated(button.mapTo(dialog, button.rect().topLeft())))
        assert not campus.grab().isNull()
    dialog.close()


def test_login_still_works_without_the_campus_image(monkeypatch, tmp_path):
    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr("src.gui.login_dialog.CAMPUS", tmp_path / "missing.png")
    dialog = LoginDialog()
    dialog.resize(984, 626)
    dialog.show()
    app.processEvents()
    assert not dialog.illustration.isVisible() and dialog.brand.isVisible()
    assert dialog.import_service.isVisible() and dialog.import_service.isEnabled()
    dialog.close()


def test_private_thread_hides_previews_and_checks_the_right_identity(tmp_path):
    from tests.test_gui import FakeWorker, snapshot
    from src.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    worker = FakeWorker()
    secret = "dm:bob#one"
    normal = "dm:bob#two"
    state = dict(snapshot(), recent=[
        {"conv": secret, "sender": "bob", "body": "a private message", "ts": 10},
        {"conv": normal, "sender": "bob", "body": "plain preview", "ts": 9},
    ], conversation_privacy={secret: "high", normal: "low"})
    window = MainWindow(worker, state)
    window.show()
    app.processEvents()
    previews = {item.key: item.preview for item in window.conversations.model().items}
    assert previews[secret] == "私密会话" and previews[normal] == "plain preview"
    window.search.setText("private message")
    window.show_search_results([state["recent"][0]])
    assert not window._history_hits
    window.open_conversation(secret)
    assert window.messages.private_media
    window.info_button.click()
    assert worker.commands[-1] == ("fingerprint", {"username": "bob"})
    window.open_conversation(normal)
    assert not window.messages.private_media
    window.close()


def test_switching_recipients_does_not_move_drafts_or_attachments(tmp_path):
    from tests.test_gui import FakeWorker, snapshot
    from src.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    worker = FakeWorker()
    window = MainWindow(worker, snapshot())
    window.show()
    window.open_conversation("dm:bob")
    window.show_history("dm:bob", [{"sender": "bob", "body": "do not show", "ts": 20}])
    window.composer.setPlainText("only for bob")
    note = tmp_path / "draft.txt"
    note.write_text("only for bob")
    window._stage_path(str(note))
    window.reply_bar.set_reply("bob", "prior message")
    window.open_conversation("group:三人组")
    app.processEvents()
    assert window._staged is None and not window.reply_bar.author
    assert not window.composer.toPlainText()
    assert not window.messages.model().rowCount()
    window.send_current()
    assert not any(action in ("send", "send_file") for action, _ in worker.commands)
    window.open_conversation("dm:bob")
    assert window.composer.toPlainText() == "only for bob"
    window.on_connection(False, "正在重连")
    window.send_current()
    assert not any(action == "send" for action, _ in worker.commands)
    assert window.composer.toPlainText() == "only for bob" and note.exists()
    window.close()


def test_resizing_reflows_message_height_before_paint():
    from tests.test_gui import FakeWorker, snapshot
    from src.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    worker = FakeWorker()
    window = MainWindow(worker, snapshot())
    window.resize(1200, 780)
    window.show()
    window.open_conversation("dm:bob")
    window.show_history("dm:bob", [
        {"sender": "bob", "body": "一起去丽娃河边拍照吧，新买的相机刚好可以试试。" * 3, "ts": 10},
        {"sender": "alice", "body": "好", "ts": 14},
    ])
    view = window.messages
    for width in (1200, 414, 1024, 460):
        window.resize(width, 620)
        for _ in range(4):
            app.processEvents()
        previous_end = -1
        for i, item in enumerate(view.items()):
            rect = view.visualRect(view.model().index(i, 0))
            layout = view.delegate.layout_for(item, rect.width())
            assert rect.height() >= layout["height"]
            assert rect.top() > previous_end
            previous_end = rect.bottom()
    window.close()
