# -*- coding: utf-8 -*-
"""Windows 平台与 UIAutomation 底层能力。"""

from .exceptions import (
    ControlNotFoundError,
    RegistryError,
    TargetNotFoundError,
    UIAError,
    UIAUnavailableError,
    WeChatError,
    WeChatNotConnectedError,
    WeChatNotFoundError,
)
from .uia_wrapper import UIAWrapper
from .window import WeChatWindow

__all__ = [
    "WeChatWindow",
    "UIAWrapper",
    "WeChatError",
    "WeChatNotFoundError",
    "WeChatNotConnectedError",
    "UIAError",
    "UIAUnavailableError",
    "ControlNotFoundError",
    "TargetNotFoundError",
    "RegistryError",
]
