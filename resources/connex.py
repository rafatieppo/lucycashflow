import sqlite3


class connect_db:
    def __init__(self, db_filename):
        self.db_filename = db_filename

    def fconnecta(self):
        conn = sqlite3.connect(self.db_filename)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn
