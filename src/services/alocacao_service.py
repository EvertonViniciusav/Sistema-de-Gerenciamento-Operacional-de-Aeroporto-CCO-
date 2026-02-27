from db import conectar

def posicao_aceita_modelo(posicao_id, modelo_id):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 1
        FROM posicao_modelo
        WHERE posicao_id = %s
        AND aeronave_id = %s
    """, (posicao_id, modelo_id))

    resultado = cursor.fetchone()
    conn.close()

    return resultado is not None


def alocar_voo(voo_id, posicao_id):
    conn = conectar()
    cursor = conn.cursor()

    # Ocupa posição
    cursor.execute(
        "UPDATE posicao SET status = 'ocupada' WHERE id = %s",
        (posicao_id,)
    )

    # Atualiza voo
    cursor.execute(
        "UPDATE voo SET status = 'alocado' WHERE id = %s",
        (voo_id,)
    )

    # Cria alocação
    cursor.execute(
        """
        INSERT INTO alocacao (voo_id, posicao_id)
        VALUES (%s, %s)
        """,
        (voo_id, posicao_id)
    )

    conn.commit()
    conn.close()
