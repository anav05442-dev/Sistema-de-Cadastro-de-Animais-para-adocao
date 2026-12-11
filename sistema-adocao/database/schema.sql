CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_usuario TEXT NOT NULL COLLATE NOCASE UNIQUE
        CHECK(length(trim(nome_usuario)) BETWEEN 3 AND 30),
    email TEXT NOT NULL COLLATE NOCASE UNIQUE
        CHECK(length(trim(email)) BETWEEN 3 AND 254),
    senha_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS animais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK(length(trim(nome)) BETWEEN 1 AND 80),
    especie TEXT NOT NULL CHECK(especie IN ('Cachorro', 'Gato')),
    idade INTEGER NOT NULL CHECK(idade BETWEEN 0 AND 100),
    porte TEXT NOT NULL CHECK(porte IN ('Pequeno', 'Médio', 'Grande')),
    descricao TEXT NOT NULL DEFAULT '' CHECK(length(descricao) <= 500),
    adotado INTEGER NOT NULL DEFAULT 0 CHECK(adotado IN (0, 1)),
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario_publicador_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    usuario_adotante_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    data_adocao TEXT
);
