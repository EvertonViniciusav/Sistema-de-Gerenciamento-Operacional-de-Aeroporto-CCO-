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

/* Locais fixos */
INSERT INTO local (nome) VALUES
('Terminal 1'),
('Terminal 2'),
('Terminal 3'),
('Remoto 1'),
('Remoto 2'),
('Carga 1');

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

/* ---------- CRIA POSIÇÕES (1–60 / 10 POR LOCAL) ---------- */
INSERT INTO posicao (numero, local_id)
SELECT n.numero, l.id
FROM (
    SELECT 1 numero UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5
    UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9 UNION ALL SELECT 10
) n
CROSS JOIN local l;

/* ---------- TABELA: AERONAVE ---------- */
CREATE TABLE aeronave (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE
);

/* Modelos de aeronaves */
INSERT INTO aeronave (nome) VALUES
('ATR 72-600'),
('Airbus A319-100'),
('Airbus A320-200'),
('Airbus A320neo'),
('Airbus A321-200'),
('Airbus A321neo'),
('Airbus A321LR'),
('Airbus A330-200'),
('Airbus A330-900'),
('Airbus A321-200P2F (carga)'),
('Boeing 737-700'),
('Boeing 737-800'),
('Boeing 737-800(BCF) (carga)'),
('Boeing 737 MAX 8'),
('Embraer E195'),
('Embraer E195-E2'),
('Boeing 777-300ER'),
('Boeing 787-9');

/* ---------- TABELA: POSICAO_MODELO ---------- */
/* Define quais modelos cada posição aceita */
CREATE TABLE posicao_modelo (
    id INT AUTO_INCREMENT PRIMARY KEY,
    posicao_id INT NOT NULL,
    aeronave_id INT NOT NULL,

    CONSTRAINT fk_pm_posicao
        FOREIGN KEY (posicao_id)
        REFERENCES posicao(id),

    CONSTRAINT fk_pm_aeronave
        FOREIGN KEY (aeronave_id)
        REFERENCES aeronave(id),

    UNIQUE (posicao_id, aeronave_id)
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

/* ---------- (OPCIONAL) HISTÓRICO DE ALOCAÇÕES ---------- */
CREATE TABLE alocacao_historico (
    id INT AUTO_INCREMENT PRIMARY KEY,
    voo_id INT,
    posicao_id INT,
    data_inicio DATETIME,
    data_fim DATETIME
);

/* =====================================================
   FIM DO SCRIPT
   ===================================================== */
