# ======================================================================
#                                         https://rafatieppo.github.io/
#                                         12-06-2020 (Atualizado v2)
# lucy_cashflow - Controle Financeiro Pessoal
# ======================================================================

from datetime import date
import os
import sqlite3

from flask import Flask, flash, redirect, render_template, request, url_for
import pandas as pd

from create_tables import init_db
from models.genextratos import genextratos
from models.genrelatorios import genrelatorios
from models.managacount import managacount
from models.managtransac import managtransac
from models.managtransf import managtransf
from resources.connex import connect_db
from resources.dbconfig import config_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "db_lucycashflow.db")
_env_db = os.environ.get("LUCY_DB_PATH", "").strip()
if _env_db:
    DB_FILENAME = _env_db if os.path.isabs(_env_db) else os.path.join(BASE_DIR, _env_db)
else:
    DB_FILENAME = DEFAULT_DB_PATH

if not os.path.exists(DB_FILENAME):
    init_db(DB_FILENAME)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "lucy-cashflow-v2-secret-key")


def get_connection():
    db_file = app.config.get("DATABASE", DB_FILENAME)
    if not os.path.exists(db_file):
        init_db(db_file)
    conn = connect_db(db_file).fconnecta()
    config_db(conn).config()
    return conn


@app.template_filter("brl")
def format_brl(value):
    try:
        num = float(value or 0.0)
    except (TypeError, ValueError):
        num = 0.0
    sign = "-" if num < 0 else ""
    abs_val = abs(num)
    formatted = f"{abs_val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sign}R$ {formatted}"


@app.template_filter("brl_abs")
def format_brl_abs(value):
    try:
        num = abs(float(value or 0.0))
    except (TypeError, ValueError):
        num = 0.0
    formatted = f"{num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def _default_date_range():
    today = date.today()
    return today.replace(day=1).isoformat(), today.isoformat()


@app.route("/")
def index():
    periodo = request.args.get("periodo", "all")
    today = date.today()
    if periodo == "month":
        date_prefix = today.strftime("%Y-%m")
        periodo_label = f"Mês Atual ({today.strftime('%m/%Y')})"
    elif periodo == "year":
        date_prefix = today.strftime("%Y")
        periodo_label = f"Ano Atual ({today.strftime('%Y')})"
    else:
        periodo = "all"
        date_prefix = None
        periodo_label = "Todo o Período"

    connection = get_connection()
    rel = genrelatorios(connection)
    contas_saldo = rel.balance_allacc()
    saldo_total_row = rel.balance_overall()
    saldo_total = float(saldo_total_row[0][0] or 0.0) if saldo_total_row else 0.0
    indicadores = rel.dashboard_indicators(date_prefix=date_prefix)
    max_conta_abs = max((abs(float(c[1] or 0.0)) for c in contas_saldo), default=0.0)

    return render_template(
        "index.html",
        periodo=periodo,
        periodo_label=periodo_label,
        saldo_total=saldo_total,
        contas_saldo=contas_saldo,
        max_conta_abs=max_conta_abs,
        total_receitas=indicadores["total_receitas"],
        total_despesas=indicadores["total_despesas"],
        resultado_periodo=indicadores["resultado_periodo"],
        top_despesas=indicadores["top_despesas"],
        recent_transactions=indicadores["recent_transactions"],
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/lancamentos", methods=["GET", "POST"])
def lancamentos():
    connection = get_connection()
    with connection:
        cursor = connection.cursor()
        ls_tipo = cursor.execute(
            "SELECT tipo_id, tipo_nome FROM tipo WHERE tipo_id <> 3 ORDER BY tipo_id;"
        ).fetchall()
        ls_conta = cursor.execute(
            "SELECT conta_id, conta_nome FROM conta ORDER BY conta_nome;"
        ).fetchall()
        ls_categoria = cursor.execute(
            "SELECT categoria_id, tipo_id, categoria_nome FROM categoria ORDER BY categoria_nome;"
        ).fetchall()
        ls_subcategoria = cursor.execute(
            "SELECT subcategoria_id, categoria_id, subcategoria_nome FROM subcategoria ORDER BY subcategoria_nome;"
        ).fetchall()

    if request.method == "POST":
        tipo = request.form.get("tipo")
        data_lanc = request.form.get("data")
        conta = request.form.get("conta")
        categoria = request.form.get("categoria")
        subcategoria = request.form.get("subcategoria")
        valor = request.form.get("valor")
        obs = request.form.get("obs", "")

        try:
            valor_float = float(str(valor).replace(",", "."))
            if valor_float <= 0:
                flash("Informe um valor maior que zero.", "warning")
                return redirect(url_for("lancamentos"))

            conn = get_connection()
            managtransac(conn).insert(
                tipo, data_lanc, conta, categoria, subcategoria, valor_float, obs
            )
            flash("Lançamento registrado com sucesso!", "success")
            return redirect(url_for("lancamentos"))
        except Exception as exc:
            flash(f"Não foi possível salvar o lançamento: {exc}", "danger")

    return render_template(
        "lancamentos.html",
        ls_tipo=ls_tipo,
        ls_conta=ls_conta,
        ls_categoria=ls_categoria,
        ls_subcategoria=ls_subcategoria,
        today_iso=date.today().isoformat(),
    )


@app.route("/transferencias", methods=["GET", "POST"])
def transferencias():
    connection = get_connection()
    with connection:
        ls_conta = connection.cursor().execute(
            "SELECT conta_id, conta_nome FROM conta ORDER BY conta_nome;"
        ).fetchall()

    if request.method == "POST":
        data_transf = request.form.get("data")
        conta_ori = request.form.get("conta_ori")
        conta_dest = request.form.get("conta_dest")
        valor = request.form.get("valor")
        obs = request.form.get("obs", "")

        if conta_ori == conta_dest:
            flash("A conta de origem e a conta de destino devem ser diferentes.", "warning")
            return redirect(url_for("transferencias"))

        try:
            valor_float = abs(float(str(valor).replace(",", ".")))
            if valor_float <= 0:
                flash("Informe um valor maior que zero para transferir.", "warning")
                return redirect(url_for("transferencias"))

            conn = get_connection()
            managtransf(conn).insert(data_transf, conta_ori, conta_dest, valor_float, obs)
            flash("Transferência entre contas registrada com sucesso!", "success")
            return redirect(url_for("transferencias"))
        except Exception as exc:
            flash(f"Erro ao registrar transferência: {exc}", "danger")

    return render_template(
        "transferencias.html",
        ls_conta=ls_conta,
        today_iso=date.today().isoformat(),
    )


@app.route("/gerenciartransac", methods=["GET", "POST"])
def gerenciartransac():
    default_di, default_df = _default_date_range()
    datai = request.form.get("datai", default_di) if request.method == "POST" else default_di
    dataf = request.form.get("dataf", default_df) if request.method == "POST" else default_df
    conta = request.form.get("conta", "0") if request.method == "POST" else "0"

    connection = get_connection()
    with connection:
        ls_conta = connection.cursor().execute(
            "SELECT conta_id, conta_nome FROM conta ORDER BY conta_nome;"
        ).fetchall()

    if request.method == "POST":
        action = request.form.get("action", "buscar")
        id_transac = request.form.get("id_transac", "").strip()
        id_transf = request.form.get("id_transf", "").strip()

        if action == "excluir":
            conn = get_connection()
            if id_transac:
                ok = managtransac(conn).delete(id_transac, conta)
                if ok:
                    flash(f"Lançamento #{id_transac} removido com sucesso.", "success")
                else:
                    flash(
                        f"Lançamento #{id_transac} não encontrado ou não pertence à conta filtrada.",
                        "warning",
                    )
            elif id_transf:
                ok = managtransf(conn).delete(id_transf, conta)
                if ok:
                    flash(f"Transferência #{id_transf} removida com sucesso.", "success")
                else:
                    flash(
                        f"Transferência #{id_transf} não encontrada ou não pertence à conta filtrada.",
                        "warning",
                    )
            else:
                flash("Informe o ID do lançamento ou da transferência que deseja excluir.", "warning")

    conn = get_connection()
    ext = genextratos(conn, conta, datai, dataf)
    table_transac = ext.ext_transac_only()
    table_transf = ext.ext_transf_only()

    return render_template(
        "gerenciartransac.html",
        ls_conta=ls_conta,
        table_transac=table_transac,
        table_transf=table_transf,
        datai=datai,
        dataf=dataf,
        selected_conta=str(conta),
    )


@app.route("/extrato", methods=["GET", "POST"])
def extrato():
    default_di, default_df = _default_date_range()
    datai = request.form.get("datai", default_di) if request.method == "POST" else default_di
    dataf = request.form.get("dataf", default_df) if request.method == "POST" else default_df
    conta = request.form.get("conta", "0") if request.method == "POST" else "0"

    connection = get_connection()
    with connection:
        ls_conta = connection.cursor().execute(
            "SELECT conta_id, conta_nome FROM conta ORDER BY conta_nome;"
        ).fetchall()

    conn = get_connection()
    ext = genextratos(conn, conta, datai, dataf)
    statem = ext.ext_bycount()
    saldo_row = ext.saldo_bycount()
    saldo_conta = float(saldo_row[0][1] or 0.0) if saldo_row else 0.0

    total_entradas = sum(float(r[6]) for r in statem if float(r[6]) > 0)
    total_saidas = sum(abs(float(r[6])) for r in statem if float(r[6]) < 0)

    return render_template(
        "extrato.html",
        ls_conta=ls_conta,
        statem=statem,
        saldo_conta=saldo_conta,
        total_entradas=total_entradas,
        total_saidas=total_saidas,
        datai=datai,
        dataf=dataf,
        selected_conta=str(conta),
    )


@app.route("/saldo")
def saldo():
    conn = get_connection()
    rel = genrelatorios(conn)
    table_allacc = rel.balance_allacc()
    table_overall = rel.balance_overall()
    saldo_total = float(table_overall[0][0] or 0.0) if table_overall else 0.0
    max_abs = max((abs(float(r[1] or 0.0)) for r in table_allacc), default=0.0)
    return render_template(
        "saldos.html",
        table_allacc=table_allacc,
        saldo_total=saldo_total,
        max_abs=max_abs,
    )


@app.route("/fluxocaixa", methods=["GET", "POST"])
def fluxocaixa():
    default_di, default_df = _default_date_range()
    datai = request.form.get("datai", default_di) if request.method == "POST" else default_di
    dataf = request.form.get("dataf", default_df) if request.method == "POST" else default_df

    conn = get_connection()
    rel = genrelatorios(conn, datai, dataf)
    inoutbalmonth = rel.inout_month()
    df_inoutbalmonth = pd.DataFrame(inoutbalmonth, columns=["data", "tipo", "valor"])

    if df_inoutbalmonth.empty:
        return render_template(
            "fluxocaixa.html",
            table_inoutbalmonth=[],
            ls_data=[],
            ls_despesa=[],
            ls_receita=[],
            ls_saldo=[],
            total_receitas=0.0,
            total_despesas=0.0,
            saldo_periodo=0.0,
            datai=datai,
            dataf=dataf,
        )

    xx = df_inoutbalmonth.pivot_table(
        index="data", columns="tipo", values="valor", aggfunc="sum", fill_value=0.0
    )
    for col in ["despesa", "receita", "saldo"]:
        if col not in xx.columns:
            xx[col] = 0.0

    xx = xx[["despesa", "receita", "saldo"]]
    xx_reset = xx.reset_index()

    ls_data = xx_reset["data"].tolist()
    ls_despesa = [abs(float(v)) for v in xx_reset["despesa"].tolist()]
    ls_receita = [float(v) for v in xx_reset["receita"].tolist()]
    ls_saldo = [float(v) for v in xx_reset["saldo"].tolist()]
    table_inoutbalmonth = xx_reset.values.tolist()

    total_receitas = sum(ls_receita)
    total_despesas = sum(ls_despesa)
    saldo_periodo = round(total_receitas - total_despesas, 2)

    return render_template(
        "fluxocaixa.html",
        table_inoutbalmonth=table_inoutbalmonth,
        ls_data=ls_data,
        ls_despesa=ls_despesa,
        ls_receita=ls_receita,
        ls_saldo=ls_saldo,
        total_receitas=total_receitas,
        total_despesas=total_despesas,
        saldo_periodo=saldo_periodo,
        datai=datai,
        dataf=dataf,
    )


@app.route("/receita", methods=["GET", "POST"])
def receita():
    default_di, default_df = _default_date_range()
    datai = request.form.get("datai", default_di) if request.method == "POST" else default_di
    dataf = request.form.get("dataf", default_df) if request.method == "POST" else default_df
    conta = request.form.get("conta", "0") if request.method == "POST" else "0"

    connection = get_connection()
    with connection:
        ls_conta = connection.cursor().execute(
            "SELECT conta_id, conta_nome FROM conta ORDER BY conta_nome;"
        ).fetchall()

    conn = get_connection()
    ext = genextratos(conn, conta, datai, dataf)
    table_in = ext.incomes()
    total_receitas = sum(float(r[6] or 0.0) for r in table_in)

    return render_template(
        "receita.html",
        ls_conta=ls_conta,
        table_in=table_in,
        total_receitas=total_receitas,
        datai=datai,
        dataf=dataf,
        selected_conta=str(conta),
    )


@app.route("/relatorio_categ", methods=["GET", "POST"])
def relatorio_categ():
    default_di, default_df = _default_date_range()
    datai = request.form.get("datai", default_di) if request.method == "POST" else default_di
    dataf = request.form.get("dataf", default_df) if request.method == "POST" else default_df

    conn = get_connection()
    rel = genrelatorios(conn, datai, dataf)
    outmonthcateg = rel.expenses_categories()
    repcateg = rel.report_categories()

    ls_cat = [row[0] for row in outmonthcateg]
    ls_vl = [abs(float(row[1] or 0.0)) for row in outmonthcateg]
    total_geral = sum(ls_vl)

    df_repcateg = pd.DataFrame(repcateg, columns=["data", "categoria", "valor"])
    if df_repcateg.empty:
        table_repcateg = []
        ls_colnames = []
        ls_rownames = []
    else:
        xx = df_repcateg.pivot_table(
            index="categoria", columns="data", values="valor", aggfunc="sum", fill_value=0.0
        )
        ls_colnames = list(xx.columns)
        ls_rownames = list(xx.index)
        table_repcateg = xx.values.tolist()

    return render_template(
        "relatorio_categ.html",
        table_outmonthcateg=outmonthcateg,
        ls_cat=ls_cat,
        ls_vl=ls_vl,
        total_geral=total_geral,
        table_repcateg=table_repcateg,
        ls_colnames=ls_colnames,
        ls_rownames=ls_rownames,
        datai=datai,
        dataf=dataf,
    )


@app.route("/relatorio_subcateg", methods=["GET", "POST"])
def relatorio_subcateg():
    default_di, default_df = _default_date_range()
    datai = request.form.get("datai", default_di) if request.method == "POST" else default_di
    dataf = request.form.get("dataf", default_df) if request.method == "POST" else default_df

    conn = get_connection()
    rel = genrelatorios(conn, datai, dataf)
    outmonthsubcateg = rel.expenses_subcategories()
    total_subcateg = sum(abs(float(r[2] or 0.0)) for r in outmonthsubcateg)

    return render_template(
        "relatorio_subcateg.html",
        table_outmonthsubcateg=outmonthsubcateg,
        total_subcateg=total_subcateg,
        datai=datai,
        dataf=dataf,
    )


@app.route("/gerenciarconta", methods=["GET", "POST"])
def gerenciarconta():
    if request.method == "POST":
        action = request.form.get("action", "criar")
        conn = get_connection()
        mgr = managacount(conn)

        if action == "criar":
            conta_nome = request.form.get("conta", "").strip()
            saldo_raw = request.form.get("saldo", "0").strip()
            if not conta_nome:
                flash("Informe o nome da conta.", "warning")
                return redirect(url_for("gerenciarconta"))
            try:
                saldo_val = float(saldo_raw.replace(",", ".")) if saldo_raw else 0.0
                if mgr.insert(conta_nome, saldo_val):
                    flash(f"Conta '{conta_nome}' adicionada com sucesso!", "success")
                else:
                    flash(f"Já existe uma conta cadastrada com o nome '{conta_nome}'.", "warning")
            except Exception as exc:
                flash(f"Erro ao cadastrar conta: {exc}", "danger")

        elif action == "renomear":
            conta_atual = request.form.get("conta_atual", "").strip()
            conta_nova = request.form.get("conta_nova", "").strip()
            if not conta_atual or not conta_nova:
                flash("Informe o nome atual e o novo nome da conta.", "warning")
            elif mgr.update(conta_atual, conta_nova):
                flash(f"Conta '{conta_atual}' renomeada para '{conta_nova}'.", "success")
            else:
                flash(f"Conta '{conta_atual}' não encontrada.", "warning")

        elif action == "excluir":
            conta_excluir = request.form.get("conta_excluir", "").strip()
            if not conta_excluir:
                flash("Selecione ou informe a conta a excluir.", "warning")
            else:
                try:
                    if mgr.delete(conta_excluir):
                        flash(f"Conta '{conta_excluir}' excluída com sucesso.", "success")
                    else:
                        flash(f"Conta '{conta_excluir}' não encontrada.", "warning")
                except sqlite3.IntegrityError:
                    flash(
                        f"Não é possível excluir '{conta_excluir}' pois existem lançamentos ou transferências vinculados a ela.",
                        "danger",
                    )

        return redirect(url_for("gerenciarconta"))

    conn = get_connection()
    contas_existentes = genrelatorios(conn).balance_allacc()
    return render_template("gerenciarconta.html", contas_existentes=contas_existentes)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
