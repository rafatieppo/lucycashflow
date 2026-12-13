# ======================================================================
#                                         https://rafatieppo.github.io/
#                                         13-06-2020 (Atualizado v2)
# file to create reports and dashboard indicators
# ======================================================================


class genrelatorios:
    def __init__(self, connection, di=None, df=None):
        self.connection = connection
        self.di = di
        self.df = df

    def balance_allacc(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = """
            SELECT conta_nome, round(sum(valor), 2)
            FROM (
                SELECT conta_nome, valor AS valor FROM transacao
                INNER JOIN conta ON transacao.conta_id = conta.conta_id
                UNION ALL
                SELECT conta_nome, valor AS valor FROM transferencia
                INNER JOIN conta ON transferencia.conta_id = conta.conta_id
                UNION ALL
                SELECT conta_nome, conta_saldo AS valor FROM conta
            )
            GROUP BY conta_nome
            ORDER BY round(sum(valor), 2) DESC;
            """
            result = cursor.execute(query)
            row = result.fetchall()
            return row if row is not None else []

    def balance_overall(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = """
            SELECT round(sum(valor), 2)
            FROM (
                SELECT conta_nome, valor AS valor FROM transacao
                INNER JOIN conta ON transacao.conta_id = conta.conta_id
                UNION ALL
                SELECT conta_nome, valor AS valor FROM transferencia
                INNER JOIN conta ON transferencia.conta_id = conta.conta_id
                UNION ALL
                SELECT conta_nome, conta_saldo AS valor FROM conta
            );
            """
            result = cursor.execute(query)
            row = result.fetchall()
            return row if row is not None else [(0.0,)]

    def inout_month(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = """
            SELECT strftime("%Y-%m", transacao.data) AS data, tipo.tipo_nome AS tipo, round(SUM(valor), 2)
            FROM transacao
            INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
            WHERE data >= ? AND data <= ?
            GROUP BY tipo, strftime("%Y-%m", data)
            UNION ALL
            SELECT strftime("%Y-%m", data), tipo, round(SUM(valor), 2)
            FROM (
                SELECT 'saldo' AS tipo, data, tipo_id, valor FROM transacao
            )
            WHERE data >= ? AND data <= ?
            GROUP BY strftime("%Y-%m", data)
            ORDER BY data ASC;
            """
            result = cursor.execute(query, (self.di, self.df, self.di, self.df))
            row = result.fetchall()
            return row if row is not None else []

    def expenses_categories(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = """
            SELECT categoria.categoria_nome AS categoria, round(SUM(valor), 2)
            FROM transacao
            INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
            WHERE data >= ? AND data <= ? AND transacao.tipo_id = 1
            GROUP BY categoria
            ORDER BY SUM(valor) ASC;
            """
            result = cursor.execute(query, (self.di, self.df))
            row = result.fetchall()
            return row if row is not None else []

    def expenses_subcategories(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = """
            SELECT categoria.categoria_nome AS categoria, subcategoria.subcategoria_nome AS subcategoria, round(SUM(valor), 2)
            FROM transacao
            INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
            INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
            WHERE data >= ? AND data <= ? AND transacao.tipo_id = 1
            GROUP BY categoria.categoria_nome, subcategoria.subcategoria_nome
            ORDER BY SUM(valor) ASC;
            """
            result = cursor.execute(query, (self.di, self.df))
            row = result.fetchall()
            return row if row is not None else []

    def report_categories(self):
        connection = self.connection
        with connection:
            cursor = connection.cursor()
            query = """
            SELECT strftime("%Y-%m", transacao.data) AS data, categoria.categoria_nome AS categoria, round(SUM(valor), 2)
            FROM transacao
            INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
            WHERE data >= ? AND data <= ? AND transacao.tipo_id = 1
            GROUP BY categoria, strftime("%Y-%m", data)
            ORDER BY data;
            """
            result = cursor.execute(query, (self.di, self.df))
            row = result.fetchall()
            return row if row is not None else []

    def dashboard_indicators(self, date_prefix=None):
        """
        Retorna indicadores consolidados para a tela inicial:
        - total_receitas
        - total_despesas
        - resultado_periodo
        - top_despesas (lista ordenada das principais despesas por categoria)
        - recent_transactions (ultimos 8 lancamentos)
        """
        connection = self.connection
        with connection:
            cursor = connection.cursor()

            if date_prefix:
                like_pattern = f"{date_prefix}%"
                rec_row = cursor.execute(
                    "SELECT COALESCE(round(SUM(valor), 2), 0) FROM transacao WHERE tipo_id = 2 AND data LIKE ?;",
                    (like_pattern,),
                ).fetchone()
                desp_row = cursor.execute(
                    "SELECT COALESCE(round(SUM(ABS(valor)), 2), 0) FROM transacao WHERE tipo_id = 1 AND data LIKE ?;",
                    (like_pattern,),
                ).fetchone()
                cat_rows = cursor.execute(
                    """
                    SELECT categoria.categoria_nome, round(SUM(ABS(transacao.valor)), 2) AS total
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    WHERE transacao.tipo_id = 1 AND transacao.data LIKE ?
                    GROUP BY categoria.categoria_nome
                    ORDER BY total DESC;
                    """,
                    (like_pattern,),
                ).fetchall()
            else:
                rec_row = cursor.execute(
                    "SELECT COALESCE(round(SUM(valor), 2), 0) FROM transacao WHERE tipo_id = 2;"
                ).fetchone()
                desp_row = cursor.execute(
                    "SELECT COALESCE(round(SUM(ABS(valor)), 2), 0) FROM transacao WHERE tipo_id = 1;"
                ).fetchone()
                cat_rows = cursor.execute(
                    """
                    SELECT categoria.categoria_nome, round(SUM(ABS(transacao.valor)), 2) AS total
                    FROM transacao
                    INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                    WHERE transacao.tipo_id = 1
                    GROUP BY categoria.categoria_nome
                    ORDER BY total DESC;
                    """
                ).fetchall()

            total_receitas = float(rec_row[0] or 0.0)
            total_despesas = float(desp_row[0] or 0.0)
            resultado_periodo = round(total_receitas - total_despesas, 2)

            soma_despesas_cat = sum(float(r[1] or 0.0) for r in cat_rows)
            top_despesas = []
            for cat_nome, val in cat_rows:
                val_f = float(val or 0.0)
                pct = round((val_f / soma_despesas_cat) * 100, 1) if soma_despesas_cat > 0 else 0.0
                top_despesas.append({
                    "categoria": cat_nome,
                    "valor": val_f,
                    "percentual": pct,
                })

            recent_rows = cursor.execute(
                """
                SELECT transacao.transacao_id, transacao.data, tipo.tipo_nome,
                       conta.conta_nome, categoria.categoria_nome,
                       subcategoria.subcategoria_nome, transacao.valor, transacao.obs
                FROM transacao
                INNER JOIN tipo ON transacao.tipo_id = tipo.tipo_id
                INNER JOIN conta ON transacao.conta_id = conta.conta_id
                INNER JOIN categoria ON transacao.categoria_id = categoria.categoria_id
                INNER JOIN subcategoria ON transacao.subcategoria_id = subcategoria.subcategoria_id
                ORDER BY transacao.data DESC, transacao.transacao_id DESC
                LIMIT 8;
                """
            ).fetchall()

            return {
                "total_receitas": total_receitas,
                "total_despesas": total_despesas,
                "resultado_periodo": resultado_periodo,
                "top_despesas": top_despesas,
                "recent_transactions": recent_rows,
            }
