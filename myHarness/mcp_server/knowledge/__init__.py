"""
知识库模块

提供知识库文档的读取、写入和版本追溯能力。
底层通过 Git 管理本地仓库（clone / pull / push）。
"""

from . import tools
