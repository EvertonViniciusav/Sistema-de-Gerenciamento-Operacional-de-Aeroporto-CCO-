from flask import Blueprint, render_template
from db import conectar

public_bp = Blueprint("public", __name__)

@public_bp.route("/")
def painel_voos():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT v.numero, a.nome AS modelo, v.status,
               p.numero AS posicao, l.nome AS local
        FROM voo v
        LEFT JOIN aeronave a ON a.id = v.modelo_id
        LEFT JOIN alocacao al ON al.voo_id = v.id
        LEFT JOIN posicao p ON p.id = al.posicao_id
        LEFT JOIN local l ON l.id = p.local_id
    """)

    voos = cursor.fetchall()
    conn.close()

    return render_template("public/painel_voos.html", voos=voos)

@public_bp.route("/painel")
def painel_publico():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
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

    return render_template("public/painel_mapa.html", posicoes=posicoes)