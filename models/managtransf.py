# ======================================================================
#                                         https://rafatieppo.github.io/
#                                         13-06-2020 (Atualizado v2)
# file to manage transferences
# ======================================================================

import datetime as dt
import random
import string


class managtransf:
    def __init__(self, connection):
        self.connection = connection

    def find_byid(self, id_transf):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = "SELECT * FROM transferencia WHERE transferencia_id = ?"
            result = cursor.execute(query, (id_transf,))
            row = result.fetchone()
            if row is not None:
                return {"Transferencia": {"id": row[0], "tipo_id": row[1], "conta_id": row[3]}}
            return {"Transferencia": {"id": -99, "tipo_id": -99, "conta_id": -99}}

    def insert(self, data, conta_id, to_conta_id, valor, obs):
        connection = self.connection
        valor_pos = abs(float(valor))
        valor_neg = -valor_pos
        now = dt.datetime.now()
        rl = (
            random.choice(string.ascii_letters)
            + f"{now.year}{now.month:02d}{now.day:02d}{now.hour:02d}{now.minute:02d}{now.second:02d}{now.microsecond}"
        )
        with connection:
            cursor = connection.cursor()
            c_ori_row = cursor.execute(
                "SELECT conta_nome FROM conta WHERE conta_id = ?;", (int(conta_id),)
            ).fetchone()
            c_dest_row = cursor.execute(
                "SELECT conta_nome FROM conta WHERE conta_id = ?;", (int(to_conta_id),)
            ).fetchone()
            nome_ori = c_ori_row[0] if c_ori_row else str(conta_id)
            nome_dest = c_dest_row[0] if c_dest_row else str(to_conta_id)

            obs_saida = obs.strip() if obs and obs.strip() else f"Transferência para {nome_dest}"
            obs_entrada = (
                f"{obs.strip()} (de {nome_ori})" if obs and obs.strip() else f"Recebido de {nome_ori}"
            )

            query = "INSERT INTO transferencia VALUES (NULL, 3, ?, ?, ?, NULL, NULL, ?, ?, ?);"
            cursor.execute(query, (data, int(conta_id), int(to_conta_id), valor_neg, obs_saida, rl))
            cursor.execute(query, (data, int(to_conta_id), int(conta_id), valor_pos, obs_entrada, rl))
            connection.commit()
        return True

    def delete(self, id_transf, contat=None):
        contafoundt = self.find_byid(id_transf)
        if contafoundt["Transferencia"]["id"] == -99:
            return False
        if contat is None or str(contat) == "0" or str(contafoundt["Transferencia"]["conta_id"]) == str(contat):
            connection = self.connection
            with connection:
                cursor = connection.cursor()
                query = "SELECT transferencia_ownkey FROM transferencia WHERE transferencia_id = ?;"
                result = cursor.execute(query, (id_transf,))
                row = result.fetchone()
                if row and row[0] is not None:
                    cursor.execute("DELETE FROM transferencia WHERE transferencia_ownkey = ?;", (row[0],))
                else:
                    cursor.execute("DELETE FROM transferencia WHERE transferencia_id = ?;", (id_transf,))
                connection.commit()
            return True
        return False
