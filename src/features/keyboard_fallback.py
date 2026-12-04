# -*- coding: utf-8 -*-
"""微信 4.2 精确目标名的键盘发送兼容路径。

该路径依赖用户提供精确的联系人或群名称，并默认打开微信会话搜索的
第一条结果。它不使用 UIA，也不使用标题栏强制焦点或线程输入附加。
"""

from __future__ import annotations

import ctypes
import time

import win32api
import win32con
import win32gui

from ..utils.clipboard_utils import set_files_to_clipboard, set_text_to_clipboard
from ..utils.logger import get_logger

logger = get_logger(__name__)

VK_V = 0x56


class KeyboardFallbackDriver:
    """使用主窗口搜索框、剪贴板和快捷键完成基础发送。"""

    def __init__(self, window):
        self._window = window

    @staticmethod
    def _dpi_scale(hwnd: int) -> float:
        try:
            return ctypes.windll.user32.GetDpiForWindow(hwnd) / 96.0
        except Exception:
            return 1.0

    @staticmethod
    def _press_key(key_code: int, hold_time: float = 0.06) -> None:
        win32api.keybd_event(key_code, 0, 0, 0)
        time.sleep(hold_time)
        win32api.keybd_event(key_code, 0, win32con.KEYEVENTF_KEYUP, 0)

    @classmethod
    def _press_ctrl(cls, key_code: int, settle_time: float = 0.2) -> None:
        win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(key_code, 0, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(key_code, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.05)
        win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(settle_time)

    def _paste_text(self, text: str) -> bool:
        if not set_text_to_clipboard(text):
            logger.error("写入微信兼容发送内容到剪贴板失败")
            return False
        self._press_ctrl(VK_V, settle_time=0.3)
        return True

    def _click_search_box(self) -> bool:
        try:
            self._window.activate()
            time.sleep(0.6)
            hwnd = self._window.hwnd
            if win32gui.GetForegroundWindow() != hwnd:
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.4)
            left, top, _right, _bottom = win32gui.GetWindowRect(
                hwnd
            )
            scale = self._dpi_scale(hwnd)
            search_x = left + int(110 * scale)
            search_y = top + int(56 * scale)
            win32api.SetCursorPos((search_x, search_y))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.06)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(1.5)
            return True
        except Exception as exc:
            logger.error(f"聚焦微信搜索框失败: {exc}")
            return False

    def _open_target_first_result(self, target: str) -> bool:
        if not self._click_search_box():
            return False

        self._press_ctrl(ord("A"), settle_time=0.1)
        self._press_key(win32con.VK_BACK)
        if not self._paste_text(str(target)):
            return False

        time.sleep(0.9)
        self._press_key(win32con.VK_RETURN)
        time.sleep(1.0)
        logger.info(f"已按精确名称打开微信搜索第一条结果: {target}")
        return True

    def open_chat(self, target: str) -> bool:
        return self._open_target_first_result(target)

    def send_text(self, target: str, message: str) -> bool:
        if not self._open_target_first_result(target):
            return False
        if not self._paste_text(message):
            return False
        self._press_key(win32con.VK_RETURN)
        time.sleep(0.6)
        logger.info(f"已通过键盘兼容模式发送消息: {target}")
        return True

    def send_current_text(self, message: str) -> bool:
        try:
            self._window.activate()
            if not self._paste_text(message):
                return False
            self._press_key(win32con.VK_RETURN)
            time.sleep(0.6)
            logger.info("已通过键盘兼容模式发送当前会话消息")
            return True
        except Exception as exc:
            logger.error(f"发送当前会话消息失败: {exc}")
            return False

    def _paste_files(self, file_paths) -> bool:
        try:
            if not set_files_to_clipboard(file_paths):
                logger.error("复制文件到剪贴板失败")
                return False
        except ValueError as exc:
            logger.error(str(exc))
            return False
        self._press_ctrl(VK_V, settle_time=0.7)
        return True

    def send_file(self, file_paths, message: str | None = None) -> bool:
        try:
            self._window.activate()
            if not self._paste_files(file_paths):
                return False
            if message and not self._paste_text(message):
                return False
            self._press_key(win32con.VK_RETURN)
            time.sleep(0.8)
            logger.info("已通过键盘兼容模式发送文件")
            return True
        except Exception as exc:
            logger.error(f"发送文件失败: {exc}")
            return False

    def send_file_to(
        self,
        target: str,
        file_paths,
        message: str | None = None,
    ) -> bool:
        if not self._open_target_first_result(target):
            return False
        if not self._paste_files(file_paths):
            return False
        if message and not self._paste_text(message):
            return False
        self._press_key(win32con.VK_RETURN)
        time.sleep(0.8)
        logger.info(f"已通过键盘兼容模式向 {target} 发送文件")
        return True
