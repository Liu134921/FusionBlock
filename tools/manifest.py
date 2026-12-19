#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""兼容壳：manifest 查询接口已迁移到 fusionblock.manifest_cli。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fusionblock.manifest_cli import main

if __name__ == '__main__':
    sys.exit(main())
