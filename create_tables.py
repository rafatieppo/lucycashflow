import sqlite3
import re


class connect_db:
    def __init__(self, db_filename):
        self.db_filename = db_filename

    def fconnecta(self):
        conn = sqlite3.connect(self.db_filename)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn


class make_tables:
    def __init__(self, connection):
        self.connection = connection

    def dchecktable(func):
        def fconnect(self, *args, **kwargs):
            with self.connection:
                cursor = self.connection.cursor()
                create_table = func()
                cursor.execute(create_table)
                self.connection.commit()
                match = re.search(r"EXISTS\s+(\w+)", create_table)
                name = match.group(1) if match else "---"
                print(f"Tabela '{name}' verificada/criada com sucesso.")
        return fconnect

    @dchecktable
    def ftb_tipo():
        return """
        CREATE TABLE IF NOT EXISTS tipo (
            tipo_id INTEGER PRIMARY KEY,
            tipo_nome TEXT NOT NULL UNIQUE
        );
        """

    @dchecktable
    def ftb_conta():
        return """
        CREATE TABLE IF NOT EXISTS conta (
            conta_id INTEGER PRIMARY KEY,
            conta_nome TEXT NOT NULL UNIQUE,
            conta_saldo DECIMAL NOT NULL DEFAULT 0
        );
        """

    @dchecktable
    def ftb_categoria():
        return """
        CREATE TABLE IF NOT EXISTS categoria (
            categoria_id INTEGER PRIMARY KEY,
            tipo_id INTEGER NOT NULL REFERENCES tipo(tipo_id),
            categoria_nome TEXT NOT NULL
        );
        """

    @dchecktable
    def ftb_subcategoria():
        return """
        CREATE TABLE IF NOT EXISTS subcategoria (
            subcategoria_id INTEGER PRIMARY KEY,
            categoria_id INTEGER NOT NULL REFERENCES categoria(categoria_id),
            subcategoria_nome TEXT NOT NULL
        );
        """

    @dchecktable
    def ftb_transacao():
        return """
        CREATE TABLE IF NOT EXISTS transacao (
            transacao_id INTEGER PRIMARY KEY,
            tipo_id INTEGER NOT NULL REFERENCES tipo(tipo_id),
            data TEXT NOT NULL,
            conta_id INTEGER NOT NULL REFERENCES conta(conta_id),
            categoria_id INTEGER NOT NULL REFERENCES categoria(categoria_id),
            subcategoria_id INTEGER NOT NULL REFERENCES subcategoria(subcategoria_id),
            valor DECIMAL NOT NULL,
            obs TEXT
        );
        """

    @dchecktable
    def ftb_transferencia():
        return """
        CREATE TABLE IF NOT EXISTS transferencia (
            transferencia_id INTEGER PRIMARY KEY,
            tipo_id INTEGER NOT NULL REFERENCES tipo(tipo_id),
            data TEXT NOT NULL,
            conta_id INTEGER NOT NULL REFERENCES conta(conta_id),
            to_conta_id INTEGER NOT NULL REFERENCES conta(conta_id),
            categoria_id INTEGER,
            subcategoria_id INTEGER,
            valor DECIMAL NOT NULL,
            obs TEXT,
            transferencia_ownkey TEXT
        );
        """

    def create_all(self):
        self.ftb_tipo()
        self.ftb_conta()
        self.ftb_categoria()
        self.ftb_subcategoria()
        self.ftb_transacao()
        self.ftb_transferencia()


class populate_tables:
    def __init__(self, connection):
        self.connection = connection

    def fpop_conta(self):
        with self.connection:
            cursor = self.connection.cursor()
            row = cursor.execute("SELECT COUNT(*) FROM conta;").fetchone()
            if row[0] == 0:
                cursor.execute(
                    "INSERT INTO conta (conta_nome, conta_saldo) VALUES (?, ?);",
                    ("MinhaCarteira", 0.0),
                )
                self.connection.commit()

    def fpop_tipo(self):
        with self.connection:
            cursor = self.connection.cursor()
            row = cursor.execute("SELECT COUNT(*) FROM tipo;").fetchone()
            if row[0] == 0:
                tipos = [(1, "despesa"), (2, "receita"), (3, "transferencia")]
                cursor.executemany(
                    "INSERT INTO tipo (tipo_id, tipo_nome) VALUES (?, ?);", tipos
                )
                self.connection.commit()

    def fpop_categoria(self):
        with self.connection:
            cursor = self.connection.cursor()
            row = cursor.execute("SELECT COUNT(*) FROM categoria;").fetchone()
            if row[0] == 0:
                categorias = [
                    (1, 1, "imposto"),
                    (2, 1, "moradia"),
                    (3, 1, "outras_despesas"),
                    (4, 2, "outras_receitas"),
                    (5, 1, "pessoal"),
                    (6, 2, "salario"),
                    (7, 1, "tx_bancaria"),
                    (8, 1, "veiculo"),
                    (9, 1, "viagem"),
                ]
                cursor.executemany(
                    "INSERT INTO categoria (categoria_id, tipo_id, categoria_nome) VALUES (?, ?, ?);",
                    categorias,
                )
                self.connection.commit()

    def fpop_subcategoria(self):
        with self.connection:
            cursor = self.connection.cursor()
            row = cursor.execute("SELECT COUNT(*) FROM subcategoria;").fetchone()
            if row[0] == 0:
                subcategorias = [
                    (1, "documentos"), (1, "iptu"), (1, "ipva"), (1, "ir"),
                    (2, "agua"), (2, "aluguel"), (2, "diarista"), (2, "eletro_eletron"),
                    (2, "energia"), (2, "interior"), (2, "internet"), (2, "manutencao"),
                    (2, "mercado"), (2, "prestacao"), (2, "telefonia"),
                    (3, "bike"), (3, "computador"), (3, "doacoes"), (3, "eletronico"),
                    (3, "emprestimo"), (3, "geral"), (3, "pet"), (3, "presente"),
                    (4, "aplicacao"), (4, "bolsa"), (4, "devolucao_emprestimo"),
                    (4, "devolucao_imposto"), (4, "diversos"), (4, "locacao"),
                    (5, "alimentacao"), (5, "calcado"), (5, "celular"), (5, "educacao"),
                    (5, "hig_saude"), (5, "lazer"), (5, "livrorevista"),
                    (5, "vestuario"), (5, "trabalho"),
                    (6, "job01"), (6, "job02"), (6, "job03"),
                    (7, "anuidade"), (7, "juro"),
                    (8, "aquisicao"), (8, "combustivel"), (8, "mecanica"), (8, "seguro"),
                    (9, "estadia"), (9, "refeicao"), (9, "transporte"),
                ]
                cursor.executemany(
                    "INSERT INTO subcategoria (categoria_id, subcategoria_nome) VALUES (?, ?);",
                    subcategorias,
                )
                self.connection.commit()

    def populate_all(self):
        self.fpop_tipo()
        self.fpop_conta()
        self.fpop_categoria()
        self.fpop_subcategoria()


def init_db(db_filename="db_lucycashflow.db"):
    cdb = connect_db(db_filename)
    conn = cdb.fconnecta()
    try:
        make_tables(conn).create_all()
        populate_tables(conn).populate_all()
    finally:
        conn.close()
