"""Testes da autenticação: o token e o isolamento entre contas.

Dois assuntos, e o segundo é o que importa mais.

O primeiro é a mecânica do token — emitir, ler, recusar o que está errado. É
código que se verifica diretamente, sem HTTP, e cada teste descreve uma forma
de ataque que a assinatura existe para impedir.

O segundo é a consequência que justifica tudo: **uma conta não alcança os dados
da outra**. Antes da autenticação, qualquer cliente que soubesse um id lia,
alterava e apagava a tarefa de qualquer pessoa. Os testes de isolamento aqui
são a prova de que isso deixou de ser possível, e são os que precisam continuar
passando para sempre.

Repare na mistura de níveis dentro de um mesmo arquivo: a primeira metade não
toca em HTTP, a segunda só fala HTTP. O critério de organização é o **assunto**,
não a técnica — e é como suítes de verdade se organizam.
"""

from datetime import timedelta

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.exceptions import NaoAutenticado, SessaoExpirada
from app.models import Usuario
from app.tokens import ALGORITMO, TokenDeAcesso

#: Segredo próprio deste arquivo, com mais de 32 bytes.
#:
#: Não é o do `conftest.py`: aqui os testes criam emissores com validades
#: artificiais, e ter o segredo à mão é o que permite decodificar um token para
#: inspecionar o conteúdo.
SEGREDO = "segredo-de-teste-com-mais-de-trinta-e-dois-bytes"


@pytest.fixture
def tokens() -> TokenDeAcesso:
    """Emissor com validade generosa, para o caminho normal.

    `TokenDeAcesso` recebe segredo e validade pelo construtor em vez de lê-los
    do ambiente. É o que permite, três testes abaixo, criar um emissor com
    validade **negativa** e verificar a expiração sem esperar uma semana.
    """
    return TokenDeAcesso(segredo=SEGREDO, validade=timedelta(hours=1))


# ---------------------------------------------------------------------------
# Mecânica do token, sem HTTP
# ---------------------------------------------------------------------------

def test_token_emitido_devolve_o_mesmo_usuario(tokens: TokenDeAcesso):
    """O caminho normal, em uma linha: o que entra é o que sai."""
    assert tokens.ler(tokens.emitir(42)) == 42


def test_token_nao_e_o_id_em_texto_puro(tokens: TokenDeAcesso):
    """O token é assinado: não dá para fabricar um escrevendo o id."""
    assert tokens.emitir(42) != "42"
    assert len(tokens.emitir(42)) > 40


def test_token_assinado_com_outro_segredo_e_recusado(tokens: TokenDeAcesso):
    """O caso que a assinatura existe para impedir.

    Sem a verificação, qualquer pessoa montaria um token com `sub` igual ao id
    de outra conta e entraria nela. O teste constrói o ataque: um segundo
    emissor, com outro segredo, emite um token perfeitamente bem-formado — e o
    nosso recusa, porque a assinatura não fecha.
    """
    intruso = TokenDeAcesso(
        segredo="outro-segredo-tambem-com-trinta-e-dois-bytes",
        validade=timedelta(hours=1),
    )
    with pytest.raises(NaoAutenticado):
        tokens.ler(intruso.emitir(42))


def test_token_alterado_e_recusado(tokens: TokenDeAcesso):
    """Trocar um caractere invalida a assinatura.

    A condicional na construção do token adulterado não é capricho: trocar os
    dois últimos caracteres por `ab` quando eles já são `ab` devolveria o token
    original, e o teste passaria a verificar o caminho normal sem avisar.
    """
    token = tokens.emitir(42)
    adulterado = token[:-2] + ("ab" if not token.endswith("ab") else "cd")
    with pytest.raises(NaoAutenticado):
        tokens.ler(adulterado)


@pytest.mark.parametrize(
    "texto_invalido", ["", "   ", "nao-e-um-token", "a.b.c", "Bearer abc"]
)
def test_texto_que_nao_e_token_e_recusado(
    tokens: TokenDeAcesso, texto_invalido: str
):
    """Cinco representantes de "isto não é um token".

    A derivação, do Dia 4: vazio e só espaços são a classe "sem conteúdo";
    `nao-e-um-token` não tem a estrutura de três partes; `a.b.c` tem a
    estrutura e não tem conteúdo válido; `Bearer abc` é o erro mais comum de
    integração — mandar o cabeçalho inteiro em vez do token.
    """
    with pytest.raises(NaoAutenticado):
        tokens.ler(texto_invalido)


def test_token_expirado_e_recusado_com_excecao_propria(tokens: TokenDeAcesso):
    """`SessaoExpirada` é separada de `NaoAutenticado` por causa da mensagem.

    "Sua sessão expirou, entre de novo" e "este token não vale nada" pedem
    reações diferentes de quem está do outro lado.

    A validade negativa é o truque que torna o teste instantâneo: o token nasce
    vencido há dez segundos.
    """
    vencido = TokenDeAcesso(segredo=SEGREDO, validade=timedelta(seconds=-10))
    with pytest.raises(SessaoExpirada):
        tokens.ler(vencido.emitir(42))


def test_sessao_expirada_tambem_e_nao_autenticado():
    """A herança é o que faz as duas responderem 401 com um só tratador.

    Um teste sobre o **desenho**, não sobre o comportamento: ele não executa
    nada da aplicação. Está aqui porque, se alguém separasse as duas exceções
    numa refatoração futura, a de expiração deixaria de ser traduzida em 401 e
    viraria um 500 — e nenhum outro teste pegaria isso.
    """
    assert issubclass(SessaoExpirada, NaoAutenticado)


def test_token_sem_sub_utilizavel_e_recusado(tokens: TokenDeAcesso):
    """Token assinado por nós, mas com conteúdo inesperado.

    Não deveria acontecer; tratar como não autenticado é melhor do que deixar
    subir um erro 500. É o tipo de caso que só aparece quando se pergunta "e se
    o dado estiver certo na forma e errado no conteúdo?".
    """
    sem_sub = jwt.encode({"outro": "campo"}, SEGREDO, algorithm=ALGORITMO)
    with pytest.raises(NaoAutenticado):
        tokens.ler(sem_sub)


def test_token_nao_guarda_dados_pessoais(tokens: TokenDeAcesso):
    """O conteúdo de um JWT é legível por qualquer um que tenha o token.

    Ele é apenas codificado em base64, não cifrado — cole um token em
    `jwt.io` e leia o conteúdo sem senha nenhuma. Nome e e-mail não podem
    estar ali.

    A asserção é por igualdade de conjunto, e não por ausência de campos
    específicos: assim um campo **novo**, qualquer que seja, quebra o teste e
    obriga a decisão a ser consciente.
    """
    conteudo = jwt.decode(tokens.emitir(42), SEGREDO, algorithms=[ALGORITMO])
    assert set(conteudo) == {"sub", "iat", "exp"}


# ---------------------------------------------------------------------------
# O cabeçalho HTTP
# ---------------------------------------------------------------------------

def test_sem_cabecalho_responde_401(cliente: TestClient):
    """401 é "não sei quem você é"; 403 seria "sei e você não pode".

    O FastAPI responderia 403 por conta própria aqui — por isso o `HTTPBearer`
    é criado com `auto_error=False`. A diferença não é purismo: o cliente trata
    401 limpando o token e mandando entrar de novo, e 403 mostrando "sem
    permissão". Trocar os dois faz o aplicativo pedir login a quem já está
    logado, ou o contrário.
    """
    assert cliente.get("/tasks").status_code == 401


@pytest.mark.parametrize(
    "cabecalho",
    [
        "token-sem-esquema",
        "Basic YWxhZGRpbjpvcGVuc2VzYW1l",
        "Bearer",
        "Bearer   ",
    ],
)
def test_cabecalho_mal_formado_responde_401(cliente: TestClient, cabecalho: str):
    """Quatro formas de errar o cabeçalho, todas com a mesma resposta.

    Esqueceu o esquema; usou o esquema errado; mandou o esquema sem token;
    mandou o esquema com espaços. Nenhuma pode virar 500 — e `Bearer   ` é o
    caso que normalmente escapa, porque o cabeçalho existe e não está vazio.
    """
    resposta = cliente.get("/tasks", headers={"Authorization": cabecalho})
    assert resposta.status_code == 401


def test_token_valido_de_conta_apagada_responde_401(
    cliente: TestClient, sessao_aberta: dict, sessao: Session
):
    """A conta sumiu, o token continua assinado — e a sessão não vale mais.

    É por isso que o usuário é buscado no banco a cada requisição, em vez de
    reconstruído a partir do token: sem a consulta, a conta apagada seguiria
    funcionando até a expiração — sete dias, neste projeto.

    Responde 401, e não 404: o problema não é o recurso pedido, é que a sessão
    não identifica mais ninguém — o que faz o cliente limpar o token.

    Note que este é o único teste do arquivo que usa as duas fixtures ao mesmo
    tempo, o `cliente` e a `sessao` de banco: é preciso apagar pelo banco o que
    a API não oferece endpoint para apagar.
    """
    autorizacao = {"Authorization": f"Bearer {sessao_aberta['accessToken']}"}
    assert cliente.get("/usuarios/eu", headers=autorizacao).status_code == 200

    apagado = sessao.get(Usuario, sessao_aberta["usuario"]["id"])
    sessao.delete(apagado)
    sessao.commit()

    assert cliente.get("/usuarios/eu", headers=autorizacao).status_code == 401


def test_openapi_declara_o_esquema_bearer(cliente: TestClient):
    """É o que faz aparecer o botão **Authorize** no `/docs`.

    Sem ele, experimentar os endpoints protegidos pela documentação interativa
    seria impossível — e a documentação interativa é o que a maioria das
    pessoas usa para entender uma API antes de integrar.
    """
    esquema = cliente.get("/openapi.json").json()
    esquemas = esquema["components"].get("securitySchemes", {})
    assert any(
        definicao.get("scheme") == "bearer" for definicao in esquemas.values()
    )


# ---------------------------------------------------------------------------
# Isolamento entre contas — a falha que a autenticação vem fechar
# ---------------------------------------------------------------------------

def tarefa_de(cliente: TestClient, sessao: dict, titulo: str) -> dict:
    """Cria uma tarefa em nome do dono da sessão informada.

    É uma fábrica, como as do Dia 2, e existe por um motivo específico: estes
    testes precisam agir como **duas** pessoas diferentes na mesma requisição,
    o que o `cliente_logado` — que tem um token fixo — não permite.
    """
    resposta = cliente.post(
        "/tasks",
        json={"titulo": titulo},
        headers={"Authorization": f"Bearer {sessao['accessToken']}"},
    )
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


def test_a_listagem_so_traz_as_tarefas_do_dono_do_token(
    cliente: TestClient, sessao_aberta: dict, outro_usuario: dict
):
    """Não existe parâmetro para pedir "as tarefas de alguém".

    Antes, `GET /tasks?usuarioId=N` devolvia as tarefas de qualquer conta. O
    parâmetro saiu da API: o dono é sempre o do token.

    O `X-Total-Count` é conferido junto porque um total que contasse as tarefas
    de todos vazaria informação mesmo com a lista correta — quem recebe
    descobriria quantas tarefas existem no sistema inteiro.
    """
    tarefa_de(cliente, sessao_aberta, "Minha")
    tarefa_de(cliente, outro_usuario, "Dele")

    minhas = cliente.get(
        "/tasks",
        headers={"Authorization": f"Bearer {sessao_aberta['accessToken']}"},
    )
    assert [t["titulo"] for t in minhas.json()] == ["Minha"]
    assert minhas.headers["X-Total-Count"] == "1"


def test_nao_se_altera_a_tarefa_de_outra_conta(
    cliente: TestClient, sessao_aberta: dict, outro_usuario: dict
):
    """O defeito exato que existia: bastava saber o id da tarefa.

    Os ids são sequenciais. Quem tem uma conta qualquer sabe que existe a
    tarefa 1, a 2, a 3 — e podia editar todas. A mensagem é conferida porque
    ela precisa dizer o que aconteceu sem revelar nada sobre a tarefa alheia.
    """
    alheia = tarefa_de(cliente, outro_usuario, "Tarefa do Bruno")

    resposta = cliente.patch(
        f"/tasks/{alheia['id']}",
        json={"titulo": "Invadida"},
        headers={"Authorization": f"Bearer {sessao_aberta['accessToken']}"},
    )
    assert resposta.status_code == 403
    assert resposta.json()["detail"] == "Esta tarefa pertence a outro usuário."


def test_nao_se_apaga_a_tarefa_de_outra_conta(
    cliente: TestClient, sessao_aberta: dict, outro_usuario: dict
):
    """A mesma verificação no `DELETE`, e ela precisa ser testada à parte.

    `PATCH` e `DELETE` são dois caminhos no código. Um deles podia ter a
    verificação e o outro não — e foi assim que a falha original existiu por
    tanto tempo sem ser notada.
    """
    alheia = tarefa_de(cliente, outro_usuario, "Tarefa do Bruno")

    resposta = cliente.delete(
        f"/tasks/{alheia['id']}",
        headers={"Authorization": f"Bearer {sessao_aberta['accessToken']}"},
    )
    assert resposta.status_code == 403


def test_a_tarefa_recusada_continua_intacta(
    cliente: TestClient, sessao_aberta: dict, outro_usuario: dict
):
    """Recusar não é o bastante: é preciso que nada tenha mudado.

    Um 403 devolvido *depois* de gravar a alteração seria **pior do que não ter
    verificação nenhuma**, porque pareceria seguro. Os dois testes anteriores
    passariam; a tarefa estaria alterada.

    É o teste mais importante do arquivo, e o que mais ensina sobre o que
    "verificar" significa: a resposta é uma evidência do que aconteceu, não a
    prova. A prova é olhar o estado depois.
    """
    dele = {"Authorization": f"Bearer {outro_usuario['accessToken']}"}
    alheia = tarefa_de(cliente, outro_usuario, "Original")

    cliente.patch(
        f"/tasks/{alheia['id']}",
        json={"titulo": "Invadida"},
        headers={"Authorization": f"Bearer {sessao_aberta['accessToken']}"},
    )

    depois = cliente.get("/tasks", headers=dele).json()
    assert [t["titulo"] for t in depois] == ["Original"]


def test_tarefa_inexistente_responde_404_e_nao_403(
    cliente_logado: TestClient,
):
    """Os dois casos são diferentes e têm códigos diferentes.

    404 é "não existe"; 403 é "existe e não é sua". Confundi-los esconderia
    qual dos dois aconteceu de quem está integrando.

    Vale notar o lado incômodo da decisão: responder 403 confirma que a tarefa
    **existe**, o que é um vazamento pequeno mas real. A alternativa — 404 para
    tudo — esconde isso e torna a depuração de integração muito mais difícil.
    Este projeto escolheu a clareza, e a decisão está registrada no manual
    técnico.
    """
    assert cliente_logado.delete("/tasks/9999").status_code == 404
