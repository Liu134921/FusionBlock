# -*- coding: utf-8 -*-
"""让 tests/ 能直接 import tools/ 下的模块（conftest.py 先于测试模块加载）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
