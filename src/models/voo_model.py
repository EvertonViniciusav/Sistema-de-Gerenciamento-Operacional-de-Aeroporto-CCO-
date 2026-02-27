from db import conectar

def listar_voos_pendentes():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT v.id, v.numero, a.nome AS modelo, v.modelo_id
        FROM voo v
        JOIN aeronave a ON a.id = v.modelo_id
        WHERE v.status = 'aguardando_alocacao'
    """)

    dados = cursor.fetchall()
    conn.close()
    return dados
