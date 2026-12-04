from types import SimpleNamespace

import pytest

from wx4py import UIAUnavailableError
from wx4py.core.exceptions import WeChatNotFoundError
from wx4py.core.window import WeChatWindow
from wx4py.features.chat import ChatWindow
from wx4py.features.keyboard_fallback import KeyboardFallbackDriver


class FakeWindow:
    def __init__(self, uia_available=False):
        self.uia_available = uia_available
        self.uia = SimpleNamespace(root=object())


def test_chat_operations_use_first_result_fallback_without_uia():
    chat = ChatWindow(FakeWindow(uia_available=False))
    calls = []
    chat._keyboard_fallback.send_text = (
        lambda target, message: calls.append((target, message)) or True
    )
    chat._keyboard_fallback.send_file = (
        lambda paths, message: calls.append((paths, message)) or True
    )

    assert chat.send_to("测试群", "hello", target_type="group") is True
    assert chat.send_file("demo.txt") is True
    assert calls == [
        ("测试群", "hello"),
        ("demo.txt", None),
    ]


def test_chat_history_still_requires_uia():
    chat = ChatWindow(FakeWindow(uia_available=False))

    with pytest.raises(UIAUnavailableError):
        chat.get_chat_history("测试群", target_type="group")


def test_activate_hidden_window_falls_back_to_direct_restore(monkeypatch):
    window = WeChatWindow()
    window._hwnd = 123
    visibility = iter([False, True])

    monkeypatch.setattr(
        "wx4py.core.window.is_window_visible",
        lambda _hwnd: next(visibility),
    )
    monkeypatch.setattr(
        window,
        "_restore_via_tray_icon",
        lambda: False,
    )
    monkeypatch.setattr(
        "wx4py.core.window.bring_window_to_front",
        lambda hwnd: hwnd == 123,
    )
    monkeypatch.setattr("wx4py.core.window.time.sleep", lambda _seconds: None)

    assert window._activate_hwnd(123) is True


def test_connect_keeps_degraded_connection_for_weixin_42(monkeypatch):
    window = WeChatWindow()
    monkeypatch.setattr(
        "wx4py.core.window.check_and_fix_registry",
        lambda: "unchanged",
    )
    monkeypatch.setattr(
        "wx4py.core.window.ensure_screen_reader_flag",
        lambda: False,
    )
    monkeypatch.setattr(
        "wx4py.core.window.find_wechat_window",
        lambda: 456,
    )
    monkeypatch.setattr(
        "wx4py.core.window.get_wechat_version",
        lambda _hwnd: "4.2.1.9",
    )
    monkeypatch.setattr(
        "wx4py.core.window.get_window_class",
        lambda _hwnd: "Qt51514QWindowIcon",
    )
    monkeypatch.setattr(window, "_activate_hwnd", lambda _hwnd: True)
    monkeypatch.setattr(
        "wx4py.core.window.UIAWrapper",
        lambda _hwnd: SimpleNamespace(root=object()),
    )
    monkeypatch.setattr(
        "wx4py.core.window._count_uia_descendants",
        lambda _root: 3,
    )
    monkeypatch.setattr("wx4py.core.window.time.sleep", lambda _seconds: None)

    assert window.connect() is True
    assert window.is_connected is True
    assert window.uia_available is False
    assert window.uia_node_count == 3
    assert window.version == "4.2.1.9"


def test_connect_still_raises_without_wechat(monkeypatch):
    window = WeChatWindow()
    monkeypatch.setattr(
        "wx4py.core.window.check_and_fix_registry",
        lambda: "unchanged",
    )
    monkeypatch.setattr(
        "wx4py.core.window.ensure_screen_reader_flag",
        lambda: False,
    )
    monkeypatch.setattr(
        "wx4py.core.window.find_wechat_window",
        lambda: None,
    )

    with pytest.raises(WeChatNotFoundError):
        window.connect()


def test_keyboard_fallback_uses_dpi_scaled_search_coordinates(monkeypatch):
    class DriverWindow:
        hwnd = 123

        @staticmethod
        def activate():
            return True

    positions = []
    monkeypatch.setattr(
        "wx4py.features.keyboard_fallback.win32gui.GetWindowRect",
        lambda _hwnd: (100, 200, 900, 800),
    )
    monkeypatch.setattr(
        "wx4py.features.keyboard_fallback.win32gui.GetForegroundWindow",
        lambda: 123,
    )
    monkeypatch.setattr(
        "wx4py.features.keyboard_fallback.win32api.SetCursorPos",
        lambda pos: positions.append(pos),
    )
    monkeypatch.setattr(
        "wx4py.features.keyboard_fallback.win32api.mouse_event",
        lambda *_args: None,
    )
    monkeypatch.setattr(
        KeyboardFallbackDriver,
        "_dpi_scale",
        staticmethod(lambda _hwnd: 1.5),
    )
    monkeypatch.setattr(
        "wx4py.features.keyboard_fallback.time.sleep",
        lambda _seconds: None,
    )

    assert KeyboardFallbackDriver(DriverWindow())._click_search_box() is True
    assert positions == [(265, 284)]
