# LucyCashFlow v2.0 — Controle Financeiro Pessoal

Aplicação web local para gestão financeira pessoal desenvolvida em **Python**, **Flask** e **SQLite3**. Projetada com foco em privacidade e simplicidade, permite controlar múltiplas contas, categorizar receitas e despesas, registrar transferências entre contas e acompanhar indicadores visuais sem enviar dados financeiros para servidores externos.

p.s. This project it is only for study proposal. Feel free to use it,
but please do not open issues. I do not intend to answer any questions. 

## Last update

- Version 2
- *Tue 2026-12-13 08:12:02 -04*, verifique os logs <a href="#logss">aqui</a>.

## Motivation

I would like to learn how to handle with databases, html, and
requests. I tough that a simple and small project could be useful to
improve my skills about computer science. Thus I tried to provide an
open source program for personal finances management. Furthermore I can
archive my spreadsheet and work on my own program. ;)

Why an app to financial management?

Organize financial book is a good way to improve life. Now days there
are several on line sheets, apps for mobile, etc. However, once your data
is on the internet, probably always it will be.
 
Thinking in privacy, `lucyCashflow` was created. It's a quite simple app
to run in your own personal machine. The functions are store,
categorize, and report money inputs and outputs. Intending to simplify
the use, some categories and sub-categories were assigned (the
categories are in Portuguese, Sorry!):



## Tecnologias Utilizadas

### Back-end e Banco de Dados
* **Python 3 (`3.7.9+`):** Linguagem principal da aplicação.
* **Flask:** Microframework web responsável pelas rotas, controle de requisições HTTP, renderização de templates Jinja2, filtros monetários customizados (`brl` e `brl_abs`) e mensagens de feedback (`flash`).
* **SQLite 3 (`sqlite3`):** Banco de dados relacional embutido, armazenado localmente no arquivo `db_lucycashflow.db` na raiz do projeto, com integridade referencial ativada (`PRAGMA foreign_keys = ON`).
* **Pandas & NumPy:** Manipulação tabular e geração de tabelas dinâmicas (`pivot_table`) para o fluxo de caixa mensal e a matriz cruzada de despesas por categoria.
* **Gunicorn / uWSGI (Opcional):** Servidores WSGI incluídos em `requirements.txt` para eventual implantação em servidores Linux.

### Front-end e Visualização
* **HTML5 & CSS3:** Interface moderna com variáveis CSS, cartões de indicadores (KPIs), tabelas responsivas e tipografia tabular para valores numéricos.
* **Bootstrap 4:** Estilização de formulários, navegação responsiva e componentes de layout (arquivos locais em `static/`).
* **JavaScript (ES6+) & jQuery Slim:** Filtragem dinâmica de categorias e subcategorias nos formulários de lançamento.
* **Chart.js v3:** Gráficos interativos de barras para saldos consolidados, fluxo de caixa mensal e ranking de despesas por categoria.

---

## Estrutura do Projeto

```text
lucy_cashflow_v2/
├── app_lucycashflow.py       # Aplicação principal Flask (rotas, filtros e conexão com o banco)
├── create_tables.py          # Criação do esquema SQLite e carga inicial de tipos/categorias/conta
├── run_create_tables.py      # Script utilitário para inicializar o banco na raiz do aplicativo
├── db_lucycashflow.db        # Banco de dados SQLite local (gerado automaticamente na raiz)
├── requirements.txt          # Lista de dependências Python
├── runtime.txt               # Versão de referência do Python
├── uwsgi.ini                 # Configuração opcional para servidor uWSGI
├── models/
│   ├── genextratos.py        # Consultas de extratos unificados, receitas e saldos filtrados
│   ├── genrelatorios.py      # Consultas de indicadores do painel, fluxo de caixa e relatórios
│   ├── managacount.py        # CRUD de contas (criar, buscar, renomear e excluir)
│   ├── managtransac.py       # Inserção e exclusão de receitas e despesas
│   └── managtransf.py        # Inserção e exclusão em partida dobrada de transferências
├── resources/
│   ├── connex.py             # Fábrica de conexão com o SQLite
│   └── dbconfig.py           # Configurações de sessão do banco (PRAGMA foreign_keys)
├── static/                   # Arquivos estáticos locais (Bootstrap CSS/JS e Chart.js)
└── templates/                # Templates HTML (Jinja2) de todas as telas do sistema
```

---

## Funcionalidades do Aplicativo

1. **Painel Financeiro / Visão Geral (`/`):**
   * Filtro rápido por período: **Mês Atual**, **Ano Atual** ou **Todo Período**.
   * Cartões de KPIs com **Saldo Total em Contas**, **Receitas**, **Despesas** e **Resultado do Período**.
   * Barras proporcionais de **Saldo por Conta** e ranking das **Principais Despesas por Categoria** com percentual de participação.
   * Tabela com os **8 últimos lançamentos** registrados.
2. **Lançamentos de Receitas e Despesas (`/lancamentos`):**
   * Cadastro de entradas (`receita`) e saídas (`despesa`) com data, conta, categoria, subcategoria, valor em reais e observação.
   * Filtro dinâmico no formulário: ao trocar o tipo ou a categoria, apenas as subcategorias correspondentes são exibidas.
   * Padronização automática de sinais no banco (valores negativos para despesas e positivos para receitas).
3. **Transferências entre Contas (`/transferencias`):**
   * Movimentação de saldo entre duas contas distintas (ex.: conta corrente para carteira ou reserva).
   * Registro em **partida dobrada** (débito na conta de origem e crédito na conta de destino) vinculados por uma chave única (`transferencia_ownkey`), ajustando os saldos individuais sem distorcer os totais de receitas e despesas.
4. **Gerenciamento de Registros (`/gerenciartransac`):**
   * Filtro por conta e intervalo de datas exibindo separadamente **Lançamentos** e **Transferências**.
   * Exclusão individual de lançamentos ou exclusão atômica de transferências (apagando simultaneamente a saída e a entrada vinculadas).
5. **Extrato Consolidado (`/extrato`):**
   * Visualização cronológica unificada de receitas, despesas e transferências por conta específica ou todas as contas.
   * Resumo superior com total de entradas, total de saídas e saldo atual da conta selecionada.
6. **Relatórios Analíticos:**
   * **Saldos por Conta (`/saldo`):** Posição consolidada de cada conta com gráfico de barras horizontais.
   * **Fluxo de Caixa Mensal (`/fluxocaixa`):** Comparativo mês a mês entre receitas, despesas e balanço líquido com gráfico agrupado e tabela detalhada.
   * **Relatório de Receitas (`/receita`):** Listagem filtrada apenas das entradas financeiras por conta e período com totalizador.
   * **Despesas por Categoria (`/relatorio_categ`):** Gráfico horizontal, ranking percentual e matriz cruzada (categoria × mês).
   * **Despesas por Subcategoria (`/relatorio_subcateg`):** Detalhamento granular dos gastos por subcategoria e sua participação percentual.
7. **Gerenciamento de Contas (`/gerenciarconta`):**
   * Cadastro de novas contas com saldo inicial, renomeação de contas existentes e exclusão de contas sem movimentações vinculadas.

---

## Análise do Sistema: Pontos Fortes, Pontos Fracos e Melhorias

### Pontos Fortes
* **Privacidade e Controle Total:** Todos os dados permanecem localmente em um único arquivo SQLite (`db_lucycashflow.db`), dispensando servidores externos ou assinaturas.
* **Backup Simplificado:** Para fazer backup ou migrar de computador, basta copiar o arquivo `db_lucycashflow.db`.
* **Consistência Contábil nas Transferências:** O uso de chave compartilhada (`transferencia_ownkey`) impede transferências órfãs e evita que movimentações entre contas próprias sejam contabilizadas como renda ou gasto.
* **Resolução Segura do Banco de Dados:** O caminho do banco é ancorado ao diretório do `app_lucycashflow.py` (`BASE_DIR`), evitando a criação acidental de bancos vazios quando o script é executado a partir de pastas diferentes.
* **Interface Clara e Responsiva:** Formatação monetária brasileira (`R$`), indicadores visuais imediatos e gráficos interativos.

### Pontos Fracos
* **Sem Autenticação de Usuário:** Não possui tela de login ou controle de acesso, sendo indicado exclusivamente para uso pessoal em máquina local confiável.
* **Ausência de Edição Direta de Lançamentos:** Para alterar o valor, data ou categoria de um lançamento já salvo, é preciso excluí-lo em *Gerenciar Registros* e lançá-lo novamente.
* **Categorias e Subcategorias Pré-definidas:** Não há tela na interface web para cadastrar ou renomear categorias e subcategorias (a estrutura inicial é definida em `create_tables.py`).
* **Sem Importação/Exportação de Arquivos:** Não possui importação de extratos bancários (OFX/CSV) nem exportação direta de relatórios para CSV, Excel ou PDF.
* **Dependência Parcial de CDN:** Embora Bootstrap e Chart.js estejam presentes em `static/`, o `base.html` referencia jQuery slim e Chart.js v3 via CDN, exigindo conexão com a internet para carregar os scripts externos.

### Melhorias Recomendadas
* Implementar funcionalidade de **edição (`UPDATE`)** para lançamentos e transferências na tela de gerenciamento.
* Criar uma página de **Gerenciamento de Categorias e Subcategorias** diretamente na interface web.
* Adicionar **importação de extratos (CSV/OFX)** e **exportação de relatórios (CSV/XLSX/PDF)**.
* Incluir suporte a **despesas parceladas e lançamentos recorrentes** (ex.: assinaturas e contas fixas mensais).
* Incorporar jQuery e Chart.js v3 localmente na pasta `static/` para operação 100% offline.
* Adicionar proteção opcional por senha/login caso o usuário deseje expor a aplicação na rede doméstica.

---

## Como Usar o Aplicativo

1. **Cadastre suas contas:** Acesse **Contas** no menu superior e crie suas contas (ex.: *Conta Corrente*, *Carteira*, *Poupança*) informando o saldo inicial de cada uma. O sistema já traz a conta padrão `MinhaCarteira` com saldo `R$ 0,00`.
2. **Registre suas movimentações:** Clique em **+ Lançar** (ou **Movimentações → Novo Lançamento**), escolha entre *Receita* ou *Despesa*, selecione a data, a conta, a categoria, a subcategoria e informe o valor.
3. **Registre transferências entre contas:** Caso mova dinheiro de uma conta para outra (ex.: saque ou Pix entre contas próprias), utilize **Movimentações → Transferência entre Contas**.
4. **Acompanhe os resultados:** Utilize o **Painel** inicial para acompanhar os saldos e as maiores categorias de gasto, ou explore os menus **Extrato** e **Relatórios** para análises por período.
5. **Corrija lançamentos incorretos:** Acesse **Movimentações → Gerenciar Registros**, filtre o período e clique em **Excluir** no item desejado.

---

## Requerimentos e Execução (Linux e Windows)

### Pré-requisitos
* **Python 3.7 ou superior** (recomendado Python 3.10+) com suporte nativo ao módulo `sqlite3`.
* **Gerenciador de pacotes `pip`** e módulo **`venv`**.
* Navegador web moderno (Chrome, Firefox, Edge, Brave, etc.).

### Execução no Linux (Ubuntu/Debian e derivados)

1. Abra o terminal e instale o Python, `pip` e `venv` (caso ainda não estejam instalados):
   ```bash
   sudo apt update
   sudo apt install -y python3 python3-pip python3-venv libsqlite3-dev
   ```
2. Acesse a pasta raiz do projeto:
   ```bash
   cd /caminho/para/lucy_cashflow_v2
   ```
3. Crie e ative um ambiente virtual Python:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
5. *(Opcional)* Inicialize manualmente o banco de dados na raiz do aplicativo (se o arquivo `db_lucycashflow.db` ainda não existir, ele também será criado automaticamente ao iniciar o app):
   ```bash
   python run_create_tables.py
   ```
6. Inicie o servidor da aplicação:
   ```bash
   python app_lucycashflow.py
   ```
7. Abra o navegador e acesse: `http://127.0.0.1:5000/`

---

### Execução no Windows (PowerShell ou Prompt de Comando)

1. Certifique-se de ter o **Python 3** instalado (disponível em [python.org](https://www.python.org/downloads/) — marque a opção **"Add Python to PATH"** durante a instalação).
2. Abra o **PowerShell** (ou CMD) e navegue até a pasta raiz do projeto:
   ```powershell
   cd C:\caminho\para\lucy_cashflow_v2
   ```
3. Crie e ative o ambiente virtual:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   *(Caso o PowerShell bloqueie a execução de scripts, libere para o usuário atual com `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` e tente ativar novamente).*
4. Instale os pacotes necessários:
   ```powershell
   pip install Flask pandas numpy
   ```
   *(Nota: No Windows, instale explicitamente `Flask pandas numpy`, pois o pacote `uwsgi` listado em `requirements.txt` é voltado apenas para servidores Unix/Linux).*
5. *(Opcional)* Crie o banco de dados inicial na raiz do projeto:
   ```powershell
   python run_create_tables.py
   ```
6. Inicie o aplicativo:
   ```powershell
   python app_lucycashflow.py
   ```
7. Abra o navegador e acesse: `http://127.0.0.1:5000/`

### Dicas Úteis de Configuração
* **Alterar a porta de execução:** Edite a última linha de `app_lucycashflow.py` para `app.run(debug=True, port=8080)` ou execute pelo terminal com `flask --app app_lucycashflow run --port 8080 --debug`.
* **Usar um banco de dados existente:** Coloque seu arquivo `db_lucycashflow.db` diretamente na pasta raiz (`lucy_cashflow_v2/`), ao lado de `app_lucycashflow.py`.

---

## Tutorial: Como Criar e Gerenciar Ambientes Python (Linux e Windows)

Um **ambiente virtual (`venv`)** cria uma pasta isolada para cada projeto Python, evitando conflitos de versões entre bibliotecas de diferentes programas instalados no seu computador.

### 1. Criar um Ambiente Virtual
Navegue até a pasta do seu projeto e execute:

* **Linux:**
  ```bash
  python3 -m venv .venv
  ```
* **Windows (PowerShell ou CMD):**
  ```powershell
  python -m venv .venv
  ```
Isso criará uma subpasta oculta chamada `.venv` contendo uma cópia isolada do interpretador Python e do `pip`.

### 2. Ativar o Ambiente Virtual
Antes de instalar pacotes ou executar o projeto, ative o ambiente:

* **Linux (Bash / Zsh):**
  ```bash
  source .venv/bin/activate
  ```
* **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
* **Windows (Prompt de Comando / CMD):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
Quando ativado com sucesso, o nome `(.venv)` aparecerá no início da linha do seu terminal.

### 3. Instalar, Listar e Atualizar Pacotes
Com o ambiente `(.venv)` ativo, todos os comandos `pip` afetam exclusivamente esse projeto:

* **Instalar pacotes específicos:**
  ```bash
  pip install Flask pandas numpy
  ```
* **Instalar a partir de um arquivo `requirements.txt`:**
  ```bash
  pip install -r requirements.txt
  ```
* **Listar pacotes instalados no ambiente:**
  ```bash
  pip list
  ```
* **Salvar as dependências atuais em um arquivo:**
  ```bash
  pip freeze > requirements.txt
  ```
* **Atualizar um pacote específico:**
  ```bash
  pip install --upgrade Flask
  ```

### 4. Desativar o Ambiente Virtual
Quando terminar de trabalhar no projeto e quiser voltar ao Python global do sistema:

* **Linux e Windows:**
  ```bash
  deactivate
  ```

### 5. Remover ou Recriar um Ambiente Virtual
Caso queira limpar tudo e começar do zero, basta desativar o ambiente e apagar a pasta `.venv`:

* **Linux:**
  ```bash
  deactivate
  rm -rf .venv
  ```
* **Windows (PowerShell):**
  ```powershell
  deactivate
  Remove-Item -Recurse -Force .venv
  ```
* **Windows (CMD):**
  ```cmd
  deactivate
  rmdir /s /q .venv
  ```


## Logs 
<a name="logss"></a> 

### Tue 2026-12-13 08:12:02 -04
- Version 2.0

### Tue 2021-07-27 19:42:37 -04
- Total of incomes has been included on incomes report

### Sun 2021-07-25 12:27:32 -04
- A incomes report has been included.

### Thu 2021-05-13 11:42:37 -04
- Improvements cashflow chart and update to jsChart 3.0

### Thu 2021-01-28 17:32:37 -04
- Reports has been updated (cashflow, balance, expenses, ...), 

### Sun 2020-09-20 10:20:11 -04
- Updated subcategories, a new one subcategory for vehicle was
added. Two weeks ago the app as deployed on Heroku
[https://lucycashflow.herokuapp.com/](https://lucycashflow.herokuapp.com/). 

### Tue 2020-07-21 19:05:54 -04
- Modeling was altered, the number of categories was decreased. Balance
for account is done. Floating point for sums has been fixed (cents).

### Sat 2020-07-04 18:00:00 -04
- Expenses by categories and subcategories was implemented.

### Sat 2020-07-04 15:33:50 -04
- Readme file improvements.

### Thu 2020-06-30 05:08:06 -04
- A bar plot (first experience with java script) with monthly cash flow
is working in `relatorio.html`. The bars show up after period assignment
and click button. At moment the code is messy. Sub directory were
created for js library.

### Thu 2020-06-25 06:18:14 -04
- A `html` with menu were create for period reports. Balance for
accounts were implemented on front end and back end

### Tue 2020-06-23 23:31:27 -04
- Period report and balance for each account on `extrato.html` and
`app_lucycashflow.py`. The queries for it are in
`./models/genextratos.py`. 

### Mon 2020-18-22 22:10:37 -04
- First README
