from db import conectar

def listar_posicoes_disponiveis_por_modelo(modelo_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT p.id, p.numero, l.nome AS local
        FROM posicao p
        JOIN local l ON l.id = p.local_id
        JOIN posicao_modelo pm ON pm.posicao_id = p.id
        WHERE p.status = 'livre'
        AND pm.aeronave_id = %s
        ORDER BY l.nome, p.numero
    """, (modelo_id,))

    dados = cursor.fetchall()
    conn.close()
    return dados


def listar_todas_posicoes():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT p.id, p.numero, p.status, l.nome AS local
        FROM posicao p
        JOIN local l ON l.id = p.local_id
        ORDER BY l.nome, p.numero
    """)

    dados = cursor.fetchall()
    conn.close()
    return dados


def atualizar_status_posicao(posicao_id, status):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE posicao SET status = %s WHERE id = %s",
        (status, posicao_id)
    )

    conn.commit()
    conn.close()
