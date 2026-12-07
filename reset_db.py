# -*- coding: utf-8 -*-
"""Reset the local SQLite database and re-seed the demo data."""

from skillbridge.db import reset_db

if __name__ == "__main__":
    reset_db()
    print("数据库已重置，并写入演示数据。")
