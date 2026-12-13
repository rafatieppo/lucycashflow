class config_db:
    def __init__(self, connection):
        self.connection = connection

    def config(self):
        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute("PRAGMA foreign_keys = ON;")
            self.connection.commit()
