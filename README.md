# 🛫 Sistema de Gerenciamento Operacional de Aeroporto (CCO)

Sistema web para gerenciamento de posições, controle de voos e
monitoramento operacional de pátio aeroportuário, com regras de
compatibilidade entre aeronaves e posições.

------------------------------------------------------------------------

## 📌 Visão Geral

O sistema permite:

-   Controle de posições (stands)
-   Controle de voos (chegadas e partidas)
-   Compatibilidade entre tipo de aeronave e posição
-   Visualização em mapa operacional
-   Atualização automática do status das posições
-   Área administrativa e área pública

Projeto desenvolvido com foco em organização de arquitetura, separação
de responsabilidades e regras de negócio operacionais.

------------------------------------------------------------------------

## 🏗️ Arquitetura do Projeto

### 🔹 Backend

-   Python
-   Flask
-   MySQL
-   Estrutura modular (Models, Routes, Services)

### 🔹 Frontend

-   HTML
-   CSS
-   JavaScript
-   Templates separados por área (Admin e Público)

------------------------------------------------------------------------

## 📂 Estrutura de Pastas

    src/
    │
    ├── models/        # Camada de modelos e entidades do sistema
    ├── routes/        # Rotas da aplicação (endpoints Flask)
    ├── services/      # Regras de negócio e lógica operacional
    │
    ├── static/
    │   ├── css/       # Arquivos de estilo
    │   └── js/        # Scripts JavaScript (auto refresh, mapa, etc.)
    │
    ├── templates/
    │   ├── admin/     # Telas administrativas
    │   └── public/    # Visualização pública do mapa operacional
    │
    ├── .env           # Variáveis de ambiente (não versionar)
    ├── app.py         # Arquivo principal da aplicação
    ├── db.py          # Conexão com banco de dados
    ├── bdBase.sql     # Script base do banco
    ├── bd_Teste.sql   # Script alternativo para testes
    ├── requirements.txt

------------------------------------------------------------------------

## ⚙️ Requisitos

-   Python 3.10+
-   MySQL Server
-   Git (opcional)

------------------------------------------------------------------------

## 📦 Instalação

### 1️⃣ Clonar o repositório

    git clone https://github.com/EvertonViniciusav/Sistema-de-Gerenciamento-Operacional-de-Aeroporto-CCO-.git
    cd Sistema-de-Gerenciamento-Operacional-de-Aeroporto-CCO

### 2️⃣ Criar ambiente virtual (recomendado)

**Windows**

    python -m venv venv
    venv\Scripts\activate

**Linux/Mac**

    python3 -m venv venv
    source venv/bin/activate

### 3️⃣ Instalar dependências

    pip install -r requirements.txt

------------------------------------------------------------------------

## 🗄️ Configuração do Banco de Dados

1.  Criar um banco no MySQL.
2.  Importar o arquivo `bdBase.sql` (ou `bd_Teste.sql` para testes).
3.  Configurar o arquivo `.env`:

```{=html}
<!-- -->
```
    DB_HOST=localhost
    DB_USER=seu_usuario
    DB_PASSWORD=sua_senha
    DB_NAME=nome_do_banco
    SECRET_KEY=sua_chave_secreta

------------------------------------------------------------------------

## ▶️ Executando o Projeto

    python app.py

ou

    flask run

Acesse no navegador:

    http://127.0.0.1:5000

------------------------------------------------------------------------

## 🧠 Funcionalidades Principais

-   Cadastro de voos
-   Controle de ocupação de posições
-   Bloqueio manual de posições
-   Validação de compatibilidade de aeronaves
-   Atualização automática do mapa operacional
-   Área administrativa protegida por login

------------------------------------------------------------------------

## 🚀 Evoluções Futuras

-   Dashboard analítico
-   Histórico operacional
-   Log de alterações
-   Integração com API externa de voos
-   Modo multi-aeroporto
-   Controle de fingers e posições remotas

------------------------------------------------------------------------

## 🔐 Segurança

-   Uso de variáveis de ambiente
-   Separação de regras de negócio
-   Estrutura preparada para expansão de níveis de acesso

------------------------------------------------------------------------

## 👨‍💻 Desenvolvimento

Projeto desenvolvido por:

**Everton Vinicius**

Focado em simular ambiente operacional real de CCO, aplicando boas
práticas de arquitetura backend, separação de responsabilidades e
organização escalável.
