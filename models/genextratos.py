# ======================================================================
#                                         https://rafatieppo.github.io/
#                                         13-06-2020 (Atualizado v2)
# file to create extrato
# ======================================================================


class genextratos:
    def __init__(self, connection, nome, di, df):
        self.connection = connection
        self.nome = nome
        self.di = di
        self.df = df

    def ext_bycount(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            if str(self.nome) == "0":
                query = """
                    SELECT transacao.transacao_id AS ID, transacao.data, tipo.tipo_nome,
                           conta.conta_nome, categoria.categoria_nome AS categoria,
                           subcategoria.subcategoria_nome AS subcategoria, valor, obs
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
                    INNER JOIN conta ON transacao.conta_id = conta.conta_id
                    INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
                    WHERE data >= ? AND data <= ?
                    UNION ALL
                    SELECT transferencia.transferencia_id AS ID, transferencia.data,
                           tipo.tipo_nome, conta.conta_nome,
                           'Transferência' AS categoria,
                           'Entre contas' AS subcategoria,
                           valor, obs
                    FROM transferencia
                    INNER JOIN conta ON transferencia.conta_id = conta.conta_id
                    INNER JOIN tipo ON transferencia.tipo_id = tipo.tipo_id
                    WHERE data >= ? AND data <= ?
                    ORDER BY data DESC, ID DESC;
                """
                result = cursor.execute(query, (self.di, self.df, self.di, self.df))
            else:
                query = """
                    SELECT transacao.transacao_id AS ID, transacao.data, tipo.tipo_nome,
                           conta.conta_nome, categoria.categoria_nome AS categoria,
                           subcategoria.subcategoria_nome AS subcategoria, valor, obs
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
                    INNER JOIN conta ON transacao.conta_id = conta.conta_id
                    INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
                    WHERE conta.conta_id = ? AND data >= ? AND data <= ?
                    UNION ALL
                    SELECT transferencia.transferencia_id AS ID, transferencia.data,
                           tipo.tipo_nome, conta.conta_nome,
                           'Transferência' AS categoria,
                           'Entre contas' AS subcategoria,
                           valor, obs
                    FROM transferencia
                    INNER JOIN conta ON transferencia.conta_id = conta.conta_id
                    INNER JOIN tipo ON transferencia.tipo_id = tipo.tipo_id
                    WHERE conta.conta_id = ? AND data >= ? AND data <= ?
                    ORDER BY data DESC, ID DESC;
                """
                result = cursor.execute(
                    query, (self.nome, self.di, self.df, self.nome, self.di, self.df)
                )
            row = result.fetchall()
            return row if row is not None else []

    def ext_transac_only(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            if str(self.nome) == "0":
                query = """
                    SELECT transacao.transacao_id AS ID, transacao.data, tipo.tipo_nome,
                           conta.conta_nome, categoria.categoria_nome AS categoria,
                           subcategoria.subcategoria_nome AS subcategoria, valor, obs
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
                    INNER JOIN conta ON transacao.conta_id = conta.conta_id
                    INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
                    WHERE data >= ? AND data <= ?
                    ORDER BY data DESC, ID DESC;
                """
                result = cursor.execute(query, (self.di, self.df))
            else:
                query = """
                    SELECT transacao.transacao_id AS ID, transacao.data, tipo.tipo_nome,
                           conta.conta_nome, categoria.categoria_nome AS categoria,
                           subcategoria.subcategoria_nome AS subcategoria, valor, obs
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
                    INNER JOIN conta ON transacao.conta_id = conta.conta_id
                    INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
                    WHERE conta.conta_id = ? AND data >= ? AND data <= ?
                    ORDER BY data DESC, ID DESC;
                """
                result = cursor.execute(query, (self.nome, self.di, self.df))
            row = result.fetchall()
            return row if row is not None else []

    def ext_transf_only(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            if str(self.nome) == "0":
                query = """
                    SELECT transferencia.transferencia_id AS ID, transferencia.data,
                           c_ori.conta_nome AS conta_origem,
                           c_dest.conta_nome AS conta_destino,
                           transferencia.valor, transferencia.obs
                    FROM transferencia
                    INNER JOIN conta AS c_ori ON transferencia.conta_id = c_ori.conta_id
                    INNER JOIN conta AS c_dest ON transferencia.to_conta_id = c_dest.conta_id
                    WHERE transferencia.data >= ? AND transferencia.data <= ?
                    ORDER BY transferencia.data DESC, ID DESC;
                """
                result = cursor.execute(query, (self.di, self.df))
            else:
                query = """
                    SELECT transferencia.transferencia_id AS ID, transferencia.data,
                           c_ori.conta_nome AS conta_origem,
                           c_dest.conta_nome AS conta_destino,
                           transferencia.valor, transferencia.obs
                    FROM transferencia
                    INNER JOIN conta AS c_ori ON transferencia.conta_id = c_ori.conta_id
                    INNER JOIN conta AS c_dest ON transferencia.to_conta_id = c_dest.conta_id
                    WHERE transferencia.conta_id = ? AND transferencia.data >= ? AND transferencia.data <= ?
                    ORDER BY transferencia.data DESC, ID DESC;
                """
                result = cursor.execute(query, (self.nome, self.di, self.df))
            row = result.fetchall()
            return row if row is not None else []

    def incomes(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            if str(self.nome) in ("0", "NA", "", "None"):
                query = """
                    SELECT transacao.transacao_id AS ID, transacao.data, tipo.tipo_nome,
                           conta.conta_nome AS conta, categoria.categoria_nome AS categoria,
                           subcategoria.subcategoria_nome AS subcategoria, valor, obs
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
                    INNER JOIN conta ON transacao.conta_id = conta.conta_id
                    INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
                    WHERE data >= ? AND data <= ? AND transacao.tipo_id = 2
                    ORDER BY data DESC, ID DESC;
                """
                result = cursor.execute(query, (self.di, self.df))
            else:
                query = """
                    SELECT transacao.transacao_id AS ID, transacao.data, tipo.tipo_nome,
                           conta.conta_nome AS conta, categoria.categoria_nome AS categoria,
                           subcategoria.subcategoria_nome AS subcategoria, valor, obs
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
                    INNER JOIN conta ON transacao.conta_id = conta.conta_id
                    INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
                    WHERE conta.conta_id = ? AND data >= ? AND data <= ? AND transacao.tipo_id = 2
                    ORDER BY data DESC, ID DESC;
                """
                result = cursor.execute(query, (self.nome, self.di, self.df))
            row = result.fetchall()
            return row if row is not None else []

    def saldo_bycount(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            if str(self.nome) == "0":
                query = """
                    SELECT 1 AS ID, COALESCE(round(SUM(valor), 2), 0) FROM (
                        SELECT COALESCE(SUM(valor), 0) AS valor FROM transacao
                        UNION ALL
                        SELECT COALESCE(SUM(valor), 0) AS valor FROM transferencia
                        UNION ALL
                        SELECT COALESCE(SUM(conta_saldo), 0) AS valor FROM conta
                    );
                """
                result = cursor.execute(query)
            else:
                query = """
                    SELECT 1 AS ID, COALESCE(round(SUM(valor), 2), 0) FROM (
                        SELECT COALESCE(SUM(valor), 0) AS valor FROM transacao
                        WHERE transacao.conta_id = ?
                        UNION ALL
                        SELECT COALESCE(SUM(valor), 0) AS valor FROM transferencia
                        WHERE transferencia.conta_id = ?
                        UNION ALL
                        SELECT COALESCE(conta_saldo, 0) AS valor FROM conta
                        WHERE conta.conta_id = ?
                    );
                """
                result = cursor.execute(query, (self.nome, self.nome, self.nome))
            row = result.fetchall()
            return row if row is not None else [(1, 0.0)]
