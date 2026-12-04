# -*- coding: utf-8 -*-
r"""检查当前微信版本与 wx4py 兼容能力。

运行：
    .\.venv\Scripts\python.exe examples\inspect\check_compatibility.py

该脚本只连接微信并读取状态，不发送消息，也不修改群设置。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src import UIAUnavailableError, WeChatClient


def main() -> None:
    wx = WeChatClient()
    try:
        wx.connect()
        print(f"微信版本: {wx.version or '未识别'}")
        print(f"连接状态: {'已连接' if wx.is_connected else '未连接'}")
        print(f"UIA 节点数: {wx.window.uia_node_count}")
        print(f"完整 UIA 能力: {'可用' if wx.uia_available else '不可用'}")

        if not wx.uia_available:
            print("当前微信版本未向 wx4py 暴露主界面控件树。")
            print("文本和文件发送将使用精确目标名的第一条搜索结果。")
            print("搜索、聊天记录、群管理和群监听暂不可用。")
            print("建议使用已测试的微信 4.1.8.29，或等待微信恢复该能力。")
            return

        print("发送、搜索、群管理和群监听能力可用。")
    except UIAUnavailableError as exc:
        print(f"兼容性检查失败: {exc}")
    finally:
        wx.disconnect()


if __name__ == "__main__":
    main()
