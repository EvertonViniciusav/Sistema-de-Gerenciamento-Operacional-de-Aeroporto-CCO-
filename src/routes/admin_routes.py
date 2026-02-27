from flask import Blueprint, render_template, request, redirect, flash
from src.models.voo_model import listar_voos_pendentes
from src.models.posicao_model import listar_posicoes_disponiveis_por_modelo
from src.services.alocacao_service import alocar_voo, posicao_aceita_modelo
from src.models.posicao_model import listar_todas_posicoes, atualizar_status_posicao
from flask import jsonify
from src.models.posicao_model import listar_posicoes_disponiveis_por_modelo
from flask import Blueprint, render_template, request, redirect, url_for
from db import conectar

admin_bp = Blueprint("admin", __name__)
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route("/alocacao", methods=["GET", "POST"])
def alocacao():
    if request.method == "POST":
        voo_id = request.form["voo_id"]
        posicao_id = request.form["posicao_id"]
        modelo_id = request.form["modelo_id"]

        if not posicao_aceita_modelo(posicao_id, modelo_id):
            flash("Essa posição não aceita esse modelo de aeronave.")
            return redirect("/admin/alocacao")

        alocar_voo(voo_id, posicao_id)
        flash("Voo alocado com sucesso!")
        return redirect("/admin/alocacao")

    voos = listar_voos_pendentes()
    posicoes = []

    if voos:
        posicoes = listar_posicoes_disponiveis_por_modelo(voos[0]["modelo_id"])

    return render_template(
        "admin/alocacao.html",
        voos=voos,
        posicoes=posicoes
    )

@admin_bp.route("/posicoes", methods=["GET", "POST"])
def posicoes():
    if request.method == "POST":
        posicao_id = request.form["posicao_id"]
        status = request.form["status"]
        atualizar_status_posicao(posicao_id, status)
        flash("Status da posição atualizado")

    posicoes = listar_todas_posicoes()
    return render_template("admin/posicoes.html", posicoes=posicoes)

@admin_bp.route("/api/posicoes/<int:modelo_id>")
def api_posicoes(modelo_id):
    posicoes = listar_posicoes_disponiveis_por_modelo(modelo_id)
    return jsonify(posicoes)

@admin_bp.route('/mapa')
def mapa_aeroporto():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)


    cursor.execute("""
    SELECT
    p.id AS posicao_id,
    p.numero,
    p.status,
    l.nome AS local_nome,
    v.numero AS voo_numero,
    a.nome AS modelo
    FROM posicoes p
    JOIN locais l ON l.id = p.local_id
    LEFT JOIN alocacoes al ON al.posicao_id = p.id
    LEFT JOIN voos v ON v.id = al.voo_id
    LEFT JOIN modelos_aeronave a ON a.id = v.modelo_id
    ORDER BY p.numero
    """)


    posicoes = cursor.fetchall()
    cursor.close()
    conn.close()


    return render_template('admin/mapa.html', posicoes=posicoes)

@admin_bp.route("/mapa")
def mapa():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            p.id AS posicao_id,
            p.numero,
            p.status,
            l.nome AS local_nome,
            v.numero AS voo_numero,
            a.nome AS modelo
        FROM posicoes p
        JOIN locais l ON l.id = p.local_id
        LEFT JOIN alocacoes al ON al.posicao_id = p.id
        LEFT JOIN voos v ON v.id = al.voo_id
        LEFT JOIN modelos_aeronave a ON a.id = v.modelo_id
        ORDER BY p.numero
    """)

    posicoes = cursor.fetchall()
    conn.close()

    return render_template("admin/mapa.html", posicoes=posicoes)


# DESALOCAR VOO
@admin_bp.route("/desalocar/<int:posicao_id>", methods=["POST"])
def desalocar(posicao_id):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM alocacoes WHERE posicao_id = %s", (posicao_id,))
    cursor.execute(
        "UPDATE posicoes SET status = 'livre' WHERE id = %s",
        (posicao_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Voo desalocado com sucesso"})


# BLOQUEAR / DESBLOQUEAR POSIÇÃO
@admin_bp.route("/bloquear/<int:posicao_id>", methods=["POST"])
def bloquear(posicao_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT status FROM posicoes WHERE id = %s",
        (posicao_id,)
    )
    atual = cursor.fetchone()["status"]

    novo_status = "bloqueada" if atual != "bloqueada" else "livre"

    cursor.execute(
        "UPDATE posicoes SET status = %s WHERE id = %s",
        (novo_status, posicao_id)
    )

    conn.commit()
    conn.close()

    return jsonify({"mensagem": f"Posição agora está {novo_status}"})

def classificar_aeronave(modelo):
    if not modelo:
        return ""

    m = modelo.lower()

    if "atr" in m or "e195" in m:
        return "regional"
    if "p2f" in m or "bcf" in m or "carga" in m:
        return "carga"
    if "330" in m or "777" in m or "787" in m:
        return "wide"
    return "narrow"


@admin_bp.route("/mapa")
def mapa():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            p.id AS posicao_id,
            p.numero,
            p.status,
            l.nome AS local_nome,
            v.numero AS voo_numero,
            a.nome AS modelo
        FROM posicoes p
        JOIN locais l ON l.id = p.local_id
        LEFT JOIN alocacoes al ON al.posicao_id = p.id
        LEFT JOIN voos v ON v.id = al.voo_id
        LEFT JOIN modelos_aeronave a ON a.id = v.modelo_id
        ORDER BY p.numero
    """)

    posicoes = cursor.fetchall()

    for p in posicoes:
        p["classe_modelo"] = classificar_aeronave(p["modelo"])

    conn.close()
    return render_template("admin/mapa.html", posicoes=posicoes)