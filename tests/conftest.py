# -*- coding: utf-8 -*-
"""让 tests/ 直接 import 仓库根目录的 fusionblock 包。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
