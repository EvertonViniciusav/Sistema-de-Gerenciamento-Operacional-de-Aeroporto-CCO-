from flask import Flask, render_template, jsonify, request
from db import conectar

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('admin/index.html')

@app.route("/mapa")
def mapa():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            p.id AS posicao_id,
            p.numero,
            p.status,
            l.nome AS local,
            v.numero AS voo,
            a.nome AS aeronave
        FROM posicao p
        JOIN local l ON l.id = p.local_id
        LEFT JOIN alocacao al ON al.posicao_id = p.id
        LEFT JOIN voo v ON v.id = al.voo_id
        LEFT JOIN aeronave a ON a.id = v.modelo_id
        ORDER BY l.id, p.numero
    """)

    posicoes = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin/mapa.html", posicoes=posicoes)


@app.route("/bloquear/<int:posicao_id>", methods=["POST"])
def bloquear(posicao_id):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE posicao SET status='bloqueada' WHERE id=%s",
        (posicao_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"status": "ok"})

@app.route("/liberar/<int:posicao_id>", methods=["POST"])
def liberar(posicao_id):
    conn = conectar()
    cursor = conn.cursor()

    # verifica se existe voo alocado
    cursor.execute(
        "SELECT voo_id FROM alocacao WHERE posicao_id = %s",
        (posicao_id,)
    )
    voo = cursor.fetchone()

    if voo:
        voo_id = voo[0]

        cursor.execute(
            "DELETE FROM alocacao WHERE posicao_id = %s",
            (posicao_id,)
        )
        cursor.execute(
            "UPDATE voo SET status = 'aguardando_alocacao' WHERE id = %s",
            (voo_id,)
        )

    cursor.execute(
        "UPDATE posicao SET status = 'livre' WHERE id = %s",
        (posicao_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"status": "ok"})

@app.route("/painel")
def painel_publico():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            v.numero AS voo,
            v.origem,
            v.destino,
            v.status,
            a.nome AS aeronave,
            l.nome AS local,
            p.numero AS posicao
        FROM voo v
        JOIN aeronave a ON v.modelo_id = a.id
        LEFT JOIN alocacao al ON al.voo_id = v.id
        LEFT JOIN posicao p ON al.posicao_id = p.id
        LEFT JOIN local l ON p.local_id = l.id
        ORDER BY v.numero
    """)

    voos = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("public/painel_voos.html", voos=voos)


@app.route("/admin/voos-disponiveis")
def voos_disponiveis():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT v.id, v.numero, a.nome AS aeronave
        FROM voo v
        JOIN aeronave a ON a.id = v.modelo_id
        WHERE v.id NOT IN (SELECT voo_id FROM alocacao)
        AND v.status != 'finalizado'
    """)

    voos = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(voos)

@app.route("/admin/desalocar/<int:posicao_id>", methods=["POST"])
def desalocar(posicao_id):
    conn = conectar()
    cursor = conn.cursor()

    # pega voo
    cursor.execute(
        "SELECT voo_id FROM alocacao WHERE posicao_id=%s",
        (posicao_id,)
    )
    voo = cursor.fetchone()

    if not voo:
        return jsonify({"erro": "Nenhum voo"}), 400

    voo_id = voo[0]

    cursor.execute(
        "DELETE FROM alocacao WHERE posicao_id=%s",
        (posicao_id,)
    )
    cursor.execute(
        "UPDATE posicao SET status='livre' WHERE id=%s",
        (posicao_id,)
    )
    cursor.execute(
        "UPDATE voo SET status='aguardando_alocacao' WHERE id=%s",
        (voo_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"status": "ok"})

@app.route("/admin")
def dashboard():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    # ===== VOOS =====
    cursor.execute("""
        SELECT 
            v.numero,
            a.nome AS modelo,
            v.origem,
            v.destino,
            v.status
        FROM voo v
        JOIN aeronave a ON v.modelo_id = a.id
        ORDER BY v.id DESC
    """)
    voos = cursor.fetchall()

    # ===== CONTADORES =====
    cursor.execute("SELECT COUNT(*) AS total FROM voo")
    total_voos = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM posicao WHERE status = 'livre'")
    livres = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM posicao WHERE status = 'ocupada'")
    ocupadas = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM posicao WHERE status = 'bloqueada'")
    bloqueadas = cursor.fetchone()["total"]

    # ===== LOCAIS + POSIÇÕES =====
    cursor.execute("SELECT * FROM local")
    locais_db = cursor.fetchall()

    locais = []

    for local in locais_db:
        cursor.execute("""
            SELECT id, numero, status
            FROM posicao
            WHERE local_id = %s
            ORDER BY numero
        """, (local["id"],))

        posicoes = cursor.fetchall()

        locais.append({
            "nome": local["nome"],
            "posicoes": posicoes
        })


    cursor.close()
    conn.close()

    return render_template(
        "admin/dashboard.html",
        voos=voos,
        locais=locais,
        total_voos=total_voos,
        livres=livres,
        ocupadas=ocupadas,
        bloqueadas=bloqueadas
    )

@app.route("/admin/posicao/status", methods=["POST"])
def atualizar_status_posicao():
    data = request.json

    numero = data.get("numero")
    local = data.get("local")
    novo_status = data.get("status")

    conn = conectar()
    cursor = conn.cursor()

    # pega o id do local
    cursor.execute(
        "SELECT id FROM local WHERE nome = %s",
        (local,)
    )
    local_id = cursor.fetchone()[0]

    # atualiza a posição
    cursor.execute("""
        UPDATE posicao
        SET status = %s
        WHERE numero = %s AND local_id = %s
    """, (novo_status, numero, local_id))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"sucesso": True})

@app.route("/admin/voos/aguardando")
def voos_aguardando():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT v.id, v.numero
        FROM voo v
        WHERE v.status = 'aguardando_alocacao'
        ORDER BY v.numero
    """)

    voos = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(voos)

@app.route("/admin/alocar", methods=["POST"])
def alocar_voo():
    data = request.json

    voo_id = data.get("voo_id")
    numero = data.get("numero")
    local_nome = data.get("local")

    conn = conectar()
    cursor = conn.cursor()

    # local
    cursor.execute("SELECT id FROM local WHERE nome = %s", (local_nome,))
    local_id = cursor.fetchone()[0]

    # posição
    cursor.execute("""
        SELECT id FROM posicao
        WHERE numero = %s AND local_id = %s AND status = 'livre'
    """, (numero, local_id))

    posicao = cursor.fetchone()
    if not posicao:
        return jsonify({"erro": "Posição indisponível"}), 400

    posicao_id = posicao[0]

    # cria alocação
    cursor.execute("""
        INSERT INTO alocacao (voo_id, posicao_id)
        VALUES (%s, %s)
    """, (voo_id, posicao_id))

    # atualiza status
    cursor.execute("UPDATE posicao SET status = 'ocupada' WHERE id = %s", (posicao_id,))
    cursor.execute("UPDATE voo SET status = 'alocado' WHERE id = %s", (voo_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"sucesso": True})

@app.route("/painel/voos-json")
def painel_voos_json():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            v.numero AS voo,
            v.origem,
            v.destino,
            v.status,
            a.nome AS aeronave,
            l.nome AS local,
            p.numero AS posicao
        FROM voo v
        JOIN aeronave a ON v.modelo_id = a.id
        LEFT JOIN alocacao al ON al.voo_id = v.id
        LEFT JOIN posicao p ON al.posicao_id = p.id
        LEFT JOIN local l ON p.local_id = l.id
        ORDER BY v.numero
    """)
    voos = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(voos)

@app.route("/admin/locais")
def listar_locais():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, nome FROM local ORDER BY nome")
    locais = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(locais)

@app.route("/admin/locais", methods=["POST"])
def cadastrar_local():
    data = request.json
    nome = data.get("nome")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("INSERT INTO local (nome) VALUES (%s)", (nome,))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"sucesso": True})

@app.route("/admin/posicoes")
def listar_posicoes():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT p.id, p.numero, p.status, l.nome AS local
        FROM posicao p
        JOIN local l ON l.id = p.local_id
        ORDER BY l.nome, p.numero
    """)
    posicoes = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(posicoes)

@app.route("/admin/posicoes", methods=["POST"])
def cadastrar_posicao():
    data = request.json
    numero = data["numero"]
    local_id = data["local_id"]

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO posicao (numero, local_id)
        VALUES (%s, %s)
    """, (numero, local_id))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"sucesso": True})

@app.route("/admin/aeronaves")
def listar_aeronaves():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, nome FROM aeronave ORDER BY nome")
    aeronaves = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(aeronaves)

@app.route("/admin/aeronaves", methods=["POST"])
def cadastrar_aeronave():
    data = request.json
    nome = data["nome"]

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("INSERT INTO aeronave (nome) VALUES (%s)", (nome,))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"sucesso": True})

@app.route("/admin/compatibilidades")
def listar_compatibilidades():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            pm.id,
            l.nome AS local,
            p.numero AS posicao,
            a.nome AS aeronave
        FROM posicao_modelo pm
        JOIN posicao p ON p.id = pm.posicao_id
        JOIN local l ON l.id = p.local_id
        JOIN aeronave a ON a.id = pm.aeronave_id
        ORDER BY l.nome, p.numero, a.nome
    """)

    dados = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(dados)

@app.route("/admin/compatibilidades", methods=["POST"])
def cadastrar_compatibilidade():
    data = request.json

    posicao_id = data["posicao_id"]
    aeronave_id = data["aeronave_id"]

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT IGNORE INTO posicao_modelo (posicao_id, aeronave_id)
        VALUES (%s, %s)
    """, (posicao_id, aeronave_id))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"sucesso": True})

@app.route("/admin/voos")
def listar_voos():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            v.id,
            v.numero,
            v.origem,
            v.destino,
            v.status,
            a.nome AS aeronave
        FROM voo v
        JOIN aeronave a ON a.id = v.modelo_id
        ORDER BY v.id DESC
    """)

    voos = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(voos)

@app.route("/admin/voos", methods=["POST"])
def cadastrar_voo():
    data = request.json

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO voo (numero, origem, destino, modelo_id)
        VALUES (%s, %s, %s, %s)
    """, (
        data["numero"],
        data["origem"],
        data["destino"],
        data["modelo_id"]
    ))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"sucesso": True})

@app.route("/mapa/dados")
def mapa_dados():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            p.id AS posicao_id,
            p.numero,
            p.status,
            l.nome AS local,
            v.numero AS voo,
            a.nome AS aeronave
        FROM posicao p
        JOIN local l ON l.id = p.local_id
        LEFT JOIN alocacao al ON al.posicao_id = p.id
        LEFT JOIN voo v ON v.id = al.voo_id
        LEFT JOIN aeronave a ON a.id = v.modelo_id
        ORDER BY l.id, p.numero
    """)

    dados = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(dados)

if __name__ == "__main__":
    app.run(debug=True)
