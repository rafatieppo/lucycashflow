# ======================================================================
#                                         https://rafatieppo.github.io/
#                                         13-06-2020 (Atualizado v2)
# file to manage transactions
# ======================================================================


class managtransac:
    def __init__(self, connection):
        self.connection = connection

    def find_byid(self, id_trans):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = "SELECT * FROM transacao WHERE transacao_id = ?"
            result = cursor.execute(query, (id_trans,))
            row = result.fetchone()
            if row is not None:
                return {"transacao": {"id": row[0], "tipo": row[1], "conta": row[3]}}
            return {"transacao": {"id": -99, "tipo": -99, "conta": -99}}

    def insert(self, tipo_id, data, conta_id, categoria_id, subcategoria_id, valor, obs):
        connection = self.connection
        valor_num = abs(float(valor))
        if int(tipo_id) == 1:
            valor_num = -valor_num
        with connection:
            cursor = connection.cursor()
            query = "INSERT INTO transacao VALUES (NULL, ?, ?, ?, ?, ?, ?, ?);"
            cursor.execute(
                query,
                (int(tipo_id), data, int(conta_id), int(categoria_id), int(subcategoria_id), valor_num, obs),
            )
            connection.commit()
        return True

    def delete(self, id_trans, conta=None):
        contafound = self.find_byid(id_trans)
        if contafound["transacao"]["id"] == -99:
            return False
        if conta is None or str(conta) == "0" or str(contafound["transacao"]["conta"]) == str(conta):
            connection = self.connection
            with connection:
                cursor = connection.cursor()
                query = "DELETE FROM transacao WHERE transacao_id = ?;"
                cursor.execute(query, (id_trans,))
                connection.commit()
            return True
        return False
