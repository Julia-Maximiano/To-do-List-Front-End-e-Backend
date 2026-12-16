"""Testes do comportamento do banco de dados.

Estes são os primeiros testes da suíte que **não** rodam só em memória: eles
gravam, consultam e esperam que o banco recuse o que não deve aceitar. É o nível
de **integração** — a conversa entre o modelo e o banco.

O teste mais importante do arquivo é o da chave estrangeira. O SQLite vem com a
verificação desligada por padrão: sem o ajuste em `app/database.py`, o banco de
desenvolvimento aceitaria dados que o PostgreSQL de produção recusaria. É
exatamente o tipo de divergência que faz um defeito aparecer só depois do
deploy — e é por isso que ela tem teste próprio.
"""

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal, engine
from app.models import Tarefa, Usuario
from tests.conftest import HashFake


def test_verificacao_de_chave_estrangeira_esta_ligada():
    """Confere o PRAGMA diretamente na conexão."""
    with engine.connect() as conexao:
        ligado = conexao.execute(text("PRAGMA foreign_keys")).scalar()
    assert ligado == 1, "a verificação de chave estrangeira do SQLite está desligada"


def test_tarefa_orfa_e_recusada_pelo_banco():
    """RN-04 no nível do banco, e não apenas no do serviço.

    O serviço já verifica se o usuário existe antes de criar a tarefa. Este teste
    é a segunda linha de defesa: mesmo que alguém insira direto pela sessão,
    passando por cima do serviço, o banco recusa.
    """
    sessao = SessionLocal()
    try:
        sessao.add(Tarefa(usuario_id=9999, titulo="Tarefa de usuário inexistente"))
        with pytest.raises(IntegrityError):
            sessao.commit()
    finally:
        sessao.rollback()
        sessao.close()


def test_tarefa_com_usuario_existente_e_aceita():
    """O contraponto do teste anterior: a restrição não bloqueia o caso válido."""
    sessao = SessionLocal()
    try:
        usuario = Usuario(nome="Ana", email="ana@exemplo.com")
        usuario._senha_hash = "fake$senha"
        sessao.add(usuario)
        sessao.commit()

        sessao.add(Tarefa(usuario_id=usuario.id, titulo="Tarefa válida"))
        sessao.commit()

        assert sessao.query(Tarefa).count() == 1
    finally:
        sessao.close()


def test_email_duplicado_e_recusado_pelo_banco(sessao):
    """A RN-01 tem duas camadas de defesa.

    O serviço de cadastro consulta antes de inserir, para devolver uma mensagem
    clara. Mas entre a consulta e a inserção há uma janela em que outra
    requisição pode cadastrar o mesmo e-mail. O `unique` da coluna é o que
    fecha essa janela — e é ele que este teste verifica.
    """
    for _ in range(2):
        usuario = Usuario(nome="Ana", email="ana@exemplo.com")
        usuario.definir_senha("senha123", HashFake())
        sessao.add(usuario)

    with pytest.raises(IntegrityError):
        sessao.commit()


def test_as_duas_tabelas_existem_no_banco():
    """Olha o banco, e não o `metadata`.

    Verificar `Base.metadata.tables` não provaria nada aqui: este arquivo
    importa `app.models` no topo, então as classes estariam registradas de
    qualquer forma. O defeito que este teste pega é outro — `criar_tabelas()`
    sem o import dos modelos roda sem erro e não cria tabela alguma.
    """
    assert set(inspect(engine).get_table_names()) == {"usuarios", "tarefas"}


def test_a_tabela_usuarios_tem_as_colunas_esperadas():
    colunas = {coluna["name"] for coluna in inspect(engine).get_columns("usuarios")}
    assert colunas == {"id", "nome", "email", "senha_hash", "criado_em"}


def test_a_coluna_do_banco_se_chama_senha_hash_e_nao_senha():
    """O atributo Python é `_senha_hash`; a coluna é `senha_hash`.

    O sublinhado comunica privacidade a quem lê o código Python, mas não tem
    por que vazar para o esquema do banco — daí o primeiro argumento do
    `Column`.
    """
    assert Usuario.__table__.columns["senha_hash"].name == "senha_hash"
