"""Configuração comum dos testes.

O pytest encontra este arquivo sozinho e aplica o que há nele a **todos** os
testes da pasta — não é preciso importá-lo em lugar nenhum. É isso que faz dele
o lugar das fixtures compartilhadas.

A suíte roda contra um SQLite em memória, criado e destruído a cada teste.
Consequência prática: não é preciso ter um servidor de banco no ar para testar,
o que permite rodar os testes em qualquer máquina do laboratório.

Hoje o arquivo ganha a segunda camada de fixtures: as que falam **HTTP**. Até
ontem os testes chamavam métodos; agora há um cliente que faz requisições, e
as fixtures montam o estado inicial pela própria API.
"""

import os

# As variáveis de ambiente são definidas **antes** de importar a aplicação, e a
# ordem é o que importa aqui: a configuração é carregada na primeira importação
# e fica em cache. Definir depois do import não teria efeito nenhum.
#
# `sqlite://` sem caminho é o banco **em memória**: ele existe enquanto a
# conexão existir e desaparece ao final. Nenhum arquivo é criado, e o banco de
# trabalho em `todo_list.db` não é tocado pela suíte — o que evita o acidente de
# uma rodada de testes apagar os dados com que você estava trabalhando.
os.environ["DATABASE_URL"] = "sqlite://"

# O segredo do token passa a ser usado de verdade a partir de hoje: o cadastro
# e o login assinam tokens com ele, e o `cliente_logado` os envia de volta.
# Valor fixo e previsível, para que as falhas sejam reproduzíveis. Não é o
# segredo da aplicação — a configuração real vem do `.env`, que a suíte não lê.
os.environ["JWT_SECRET"] = "segredo-de-teste-nao-usar-em-producao"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.database import Base, SessionLocal, criar_tabelas, engine  # noqa: E402
from app.dependencies import obter_hasher  # noqa: E402
from app.main import app  # noqa: E402
from app.security import HashDeSenha  # noqa: E402


class HashFake(HashDeSenha):
    """Hash previsível e instantâneo, para uso exclusivo nos testes.

    É um **dublê de teste**: um substituto que cumpre o mesmo contrato do objeto
    real e serve a um propósito diferente.

    Existe porque o bcrypt é lento **de propósito** — cada hash custa centenas
    de milissegundos, justamente para encarecer um ataque de força bruta. Uma
    suíte que cria dezenas de usuários pagaria esse custo em cada um, sem
    testar nada de novo: o que esses testes verificam é se a senha foi
    guardada como hash, não se o algoritmo é resistente.

    Só é possível substituir porque `HashDeSenha` é uma classe abstrata, e tanto
    a aplicação quanto o teste dependem do contrato, não da implementação. É o
    polimorfismo pagando uma conta concreta.

    O formato `fake$senha` é legível de propósito: quando um teste falha, a
    mensagem mostra exatamente qual senha foi usada. Em produção isso seria uma
    falha grave de segurança — e é por isso que esta classe nunca sai de
    `tests/`.

    A resistência do algoritmo real continua verificada, em
    `test_seguranca.py`, que usa o `HashBcrypt` de verdade.
    """

    def gerar(self, senha: str) -> str:
        return f"fake${senha}"

    def verificar(self, senha: str, hash_armazenado: str) -> bool:
        return hash_armazenado == self.gerar(senha)


@pytest.fixture(autouse=True)
def banco_limpo():
    """Garante um banco vazio no início e no fim de cada teste.

    `autouse=True` aplica esta fixture a todos os testes, sem que nenhum precise
    pedi-la. É o que torna o isolamento uma garantia e não uma disciplina: não
    existe teste que "esqueceu" de limpar o banco.

    O que vem antes do `yield` roda antes do teste; o que vem depois, ao final —
    inclusive se o teste falhar.
    """
    Base.metadata.drop_all(bind=engine)
    criar_tabelas()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sessao() -> Session:
    """Sessão de banco para os testes que precisam gravar direto.

    A maior parte dos testes não precisa dela: as regras de domínio valem no
    objeto em memória, e os testes de API passam pelo `cliente`. Esta fixture é
    para o que só o banco pode provar — as restrições do esquema.

    O `rollback()` antes do `close()` desfaz qualquer transação que o teste
    tenha deixado aberta. Sem ele, um teste que falha no meio de um `commit()`
    deixaria a sessão em estado inconsistente para o próximo.
    """
    sessao = SessionLocal()
    try:
        yield sessao
    finally:
        sessao.rollback()
        sessao.close()


# ---------------------------------------------------------------------------
# Fixtures de HTTP — entram no Dia 5
# ---------------------------------------------------------------------------

@pytest.fixture
def cliente(banco_limpo) -> TestClient:
    """Cliente HTTP **sem** autenticação, com o hash substituído pelo rápido.

    Serve para os endpoints públicos (cadastro e login) e para verificar que os
    protegidos recusam quem não se identificou. Os testes que precisam de uma
    sessão aberta usam `cliente_logado`.

    Duas decisões que valem ser lidas com atenção:

    **`dependency_overrides`** é o mecanismo do FastAPI para trocar uma
    dependência durante o teste. A aplicação pede `obter_hasher`; aqui o
    `HashFake` é posto no lugar, e o serviço nem sabe da substituição — recebe
    um objeto que cumpre o contrato `HashDeSenha`, como sempre. É o mesmo dublê
    do Dia 4, agora injetado pela borda em vez de passado à mão.

    O `finally` com `clear()` é obrigatório, e pelo mesmo motivo do
    `monkeypatch`: `app` é um objeto global, compartilhado por todos os testes.
    Uma substituição que não fosse desfeita vazaria para o teste seguinte — e
    seria o problema de isolamento do Dia 3 reaparecendo em outra forma.

    **`TestClient(app)` é usado sem `with` de propósito.** Com `with`, o cliente
    dispara o ciclo de vida da aplicação, que tentaria criar as tabelas de novo.
    Quem cuida disso é a fixture `banco_limpo`, pedida explicitamente aqui no
    parâmetro para garantir a ordem: banco limpo primeiro, cliente depois.
    """
    app.dependency_overrides[obter_hasher] = HashFake
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def sessao_aberta(cliente: TestClient) -> dict:
    """Cadastra um usuário e devolve a resposta do cadastro: token e usuário.

    O cadastro já devolve a sessão aberta, então um único POST basta — não é
    preciso cadastrar e depois fazer login.

    O `assert` dentro da fixture não é um teste: é uma **pré-condição**, como as
    do Dia 3. Se o cadastro falhar, o erro aparece aqui, com o corpo da resposta
    na mensagem, em vez de se transformar em um `KeyError` incompreensível
    dentro do teste que pediu a fixture.
    """
    resposta = cliente.post(
        "/usuarios",
        json={"nome": "Ana Souza", "email": "ana@exemplo.com", "senha": "senha123"},
    )
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


@pytest.fixture
def usuario(sessao_aberta: dict) -> dict:
    """Um usuário já cadastrado, pronto para receber tarefas.

    Uma fixture pode pedir outra: esta depende de `sessao_aberta`, que depende
    de `cliente`, que depende de `banco_limpo`. O pytest monta a cadeia inteira
    na ordem certa, e um teste que pede só `usuario` recebe tudo isso de graça.
    """
    return sessao_aberta["usuario"]


@pytest.fixture
def token(sessao_aberta: dict) -> str:
    """O token de acesso do usuário da fixture `usuario`.

    `usuario` e `token` pedem a **mesma** `sessao_aberta`. O pytest cria cada
    fixture uma única vez por teste, então os dois vêm do mesmo cadastro — o
    token identifica exatamente aquele usuário, e não um segundo parecido.
    """
    return sessao_aberta["accessToken"]


@pytest.fixture
def cliente_logado(cliente: TestClient, token: str) -> TestClient:
    """Cliente HTTP que envia `Authorization: Bearer <token>` em toda chamada.

    O cabeçalho entra nos *headers* padrão do cliente em vez de ser repetido em
    cada requisição: o que cada teste verifica é o comportamento do endpoint,
    não a montagem do cabeçalho — essa será verificada uma vez, amanhã, em
    `test_autenticacao.py`.
    """
    cliente.headers["Authorization"] = f"Bearer {token}"
    return cliente


@pytest.fixture
def outro_usuario(cliente: TestClient) -> dict:
    """Uma segunda conta, com a sua própria sessão.

    Existe para os testes de isolamento: provar que uma conta não alcança as
    tarefas da outra exige duas contas de verdade. Hoje é usada por um único
    teste; amanhã ela carrega o dia inteiro.
    """
    resposta = cliente.post(
        "/usuarios",
        json={"nome": "Bruno Lima", "email": "bruno@exemplo.com", "senha": "senha456"},
    )
    assert resposta.status_code == 201, resposta.text
    return resposta.json()
