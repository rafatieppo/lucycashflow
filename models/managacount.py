# ======================================================================
#                                         https://rafatieppo.github.io/
#                                         13-06-2020 (Atualizado v2)
# file to manage account
# ======================================================================


class managacount:
    def __init__(self, connection):
        self.connection = connection

    def find_byname(self, nome):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = "SELECT * FROM conta WHERE conta_nome = ?"
            result = cursor.execute(query, (nome,))
            row = result.fetchone()
            if row is not None:
                return {"conta": {"conta_id": row[0], "conta_nome": row[1]}}
            return None

    def insert(self, nome, saldo):
        conta = self.find_byname(nome)
        if conta is None:
            connection = self.connection
            with connection:
                cursor = connection.cursor()
                query = "INSERT INTO conta VALUES (NULL, ?, ?);"
                cursor.execute(query, (nome, saldo))
                connection.commit()
            return True
        return False

    def delete(self, nome):
        conta = self.find_byname(nome)
        if conta is not None:
            connection = self.connection
            with connection:
                cursor = connection.cursor()
                query = "DELETE FROM conta WHERE conta_nome = ?;"
                cursor.execute(query, (nome,))
                connection.commit()
            return True
        return False

    def update(self, nome, novonome):
        conta = self.find_byname(nome)
        if conta is not None:
            connection = self.connection
            with connection:
                cursor = connection.cursor()
                query = "UPDATE conta SET conta_nome = ? WHERE conta_nome = ?;"
                cursor.execute(query, (novonome, nome))
                connection.commit()
            return True
        return False
