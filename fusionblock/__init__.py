# -*- coding: utf-8 -*-
"""FusionBlock 构建管线（纯 Python）。

入口：python3 -m fusionblock <command>
  fetch / build / check / latest / all / manifest

设计约束（见 AGENTS.md）：
  - 产物文件名与位置是对外契约，永远在仓库根目录；
  - 合并化简必须等价，不得顺手扩大或缩小拦截范围；
  - 只依赖标准库。
"""
