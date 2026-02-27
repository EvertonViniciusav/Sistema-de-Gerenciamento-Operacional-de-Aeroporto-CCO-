/* =====================================================
   SISTEMA DE ALOCAÇÃO DE VOOS – BANCO DE DADOS
   Banco: aeroporto
   ===================================================== */

/* ---------- CRIA BANCO ---------- */
CREATE DATABASE IF NOT EXISTS aeroporto
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE aeroporto;

/* ---------- TABELA: LOCAL ---------- */
CREATE TABLE local (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(50) NOT NULL UNIQUE
);

/* ---------- TABELA: POSICAO ---------- */
CREATE TABLE posicao (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero INT NOT NULL,
    local_id INT NOT NULL,
    status ENUM('livre', 'ocupada', 'bloqueada') DEFAULT 'livre',

    CONSTRAINT fk_posicao_local
        FOREIGN KEY (local_id)
        REFERENCES local(id),

    UNIQUE (numero, local_id)
);

/* ---------- TABELA: AERONAVE ---------- */
CREATE TABLE aeronave (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE
);

/* ---------- TABELA: VOO ---------- */
CREATE TABLE voo (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero VARCHAR(20) NOT NULL,
    modelo_id INT NOT NULL,
    origem VARCHAR(50),
    destino VARCHAR(50),
    status ENUM(
        'chegando',
        'aguardando_alocacao',
        'alocado',
        'embarque',
        'finalizado'
    ) DEFAULT 'aguardando_alocacao',

    CONSTRAINT fk_voo_modelo
        FOREIGN KEY (modelo_id)
        REFERENCES aeronave(id)
);

/* ---------- TABELA: ALOCACAO ---------- */
CREATE TABLE alocacao (
    id INT AUTO_INCREMENT PRIMARY KEY,
    voo_id INT NOT NULL,
    posicao_id INT NOT NULL,
    data_hora DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_alocacao_voo
        FOREIGN KEY (voo_id)
        REFERENCES voo(id),

    CONSTRAINT fk_alocacao_posicao
        FOREIGN KEY (posicao_id)
        REFERENCES posicao(id),

    UNIQUE (voo_id)
);

/* =====================================================
   FIM DO SCRIPT
   ===================================================== */
