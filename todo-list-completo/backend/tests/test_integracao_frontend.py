"""O contrato com o front-end, verificado como teste.

Os outros arquivos da suíte verificam se a API faz o que esta API promete.
Este verifica uma coisa diferente: se ela fala **exatamente** o que o front-end
em React sabe consumir.

A diferença importa porque este contrato não está no código de nenhum dos dois
lados — ele está no formato do JSON e no vocabulário dos parâmetros. Um
`rename` bem-intencionado de `criadoEm` para `criado_em`, ou um valor novo no
enum de ordenação, passaria por toda a suíte sem falhar e quebraria a
integração só na hora de ligar as duas pontas.

**O front-end ainda não consome esta API** — continua mockado no
`localStorage`, e a integração é uma fase posterior do roteiro dele. Estes
testes travam a parte do contrato que já está pronta, para que ela não se mova
enquanto a outra parte espera. O que eles verificam é o que o mock **já**
produz e consome hoje, e que a migração não deveria precisar mudar.

A exceção é a seção de autenticação, no fim: ali o contrato é novo, e os testes
descrevem o que o cliente vai precisar fazer.

Cada teste aqui aponta para o arquivo do front-end que depende dele. É o que
transforma o arquivo em documento de integração: quem for fazer a Fase 9 lê
daqui o que pode contar que a API entrega.
"""

from datetime import date, timedelta

from fastapi.testclient import TestClient


def criar_tarefa(cliente: TestClient, **campos) -> dict:
    """Cria uma tarefa pela API e devolve o JSON da resposta.

    Não recebe o dono: ele vem do token do cliente informado.
    """
    corpo = {"titulo": "Tarefa"}
    corpo.update(campos)
    resposta = cliente.post("/tasks", json=corpo)
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


# ---------------------------------------------------------------------------
# Nomes dos campos — `@typedef Task` e `@typedef Usuario` dos services
# ---------------------------------------------------------------------------

def test_tarefa_tem_exatamente_os_campos_do_typedef(cliente_logado: TestClient):
    """Os campos declarados no `@typedef Task` de `taskService.js`.

    Nem a mais nem a menos: um campo faltando quebra a tela, e um campo extra
    indica que o domínio vazou para a borda. A igualdade de conjunto é o que
    pega os dois casos de uma vez.
    """
    tarefa = criar_tarefa(cliente_logado)
    assert set(tarefa) == {
        "id",
        "usuarioId",
        "titulo",
        "status",
        "prioridade",
        "prazo",
        "criadoEm",
        "atualizadoEm",
        "concluidoEm",
    }


def test_usuario_tem_exatamente_os_campos_publicos(usuario: dict):
    """O `@typedef Usuario` menos a senha.

    O mock guardava `senha` em texto puro e o próprio front registra que não
    usa esse campo para nada. Aqui ele não existe — nem como hash.

    **Este teste também teria pegado o defeito de ontem**, e por um caminho
    diferente: ele não procura a palavra `senhaHash` no texto da resposta, ele
    exige que o conjunto de campos seja *exatamente* este. Duas formas de
    verificar a mesma propriedade, e é bom que existam as duas.
    """
    assert set(usuario) == {"id", "nome", "email", "criadoEm"}


def test_sessao_tem_os_campos_que_o_authcontext_vai_consumir(sessao_aberta: dict):
    """O que `AuthContext.login` e `AuthContext.cadastrar` vão receber.

    O usuário vem junto com o token para que entrar seja uma chamada só — o
    cliente precisa do nome para a saudação e do id para as chaves de lista.
    """
    assert set(sessao_aberta) == {"accessToken", "tokenType", "usuario"}
    assert sessao_aberta["tokenType"] == "bearer"


# ---------------------------------------------------------------------------
# Datas — `new Date(...)` no `ordenar()` de useTasks.js e no utils/tasks.js
# ---------------------------------------------------------------------------

def test_datas_saem_em_utc_declarado(cliente_logado: TestClient, usuario: dict):
    """Toda data e hora termina em `Z`, como as fixtures do front-end.

    `new Date('2026-01-01T10:00:00')` é lido pelo JavaScript como horário
    **local do navegador**; com `Z` no fim, é lido como UTC. Sem o sufixo, um
    servidor em UTC e um navegador em Brasília discordariam em três horas — e o
    sintoma seria "a tarefa que concluí agora aparece como concluída às 7h".

    É um defeito de uma letra, invisível em revisão de código, e este teste é o
    que o impede de voltar.
    """
    tarefa = criar_tarefa(cliente_logado)
    concluida = cliente_logado.patch(
        f"/tasks/{tarefa['id']}", json={"status": "concluida"}
    ).json()

    assert tarefa["criadoEm"].endswith("Z")
    assert tarefa["atualizadoEm"].endswith("Z")
    assert concluida["concluidoEm"].endswith("Z")
    assert usuario["criadoEm"].endswith("Z")


def test_prazo_continua_sendo_so_a_data(cliente_logado: TestClient):
    """`prazo` é `YYYY-MM-DD`, sem hora e sem fuso.

    O `formatarPrazo` do front monta `new Date(prazo + 'T00:00:00')` para
    tratar o prazo como meia-noite local. Mandar hora ou fuso aqui
    reintroduziria o desvio de um dia que esse código evita.
    """
    tarefa = criar_tarefa(cliente_logado, prazo="2026-03-15")
    assert tarefa["prazo"] == "2026-03-15"


# ---------------------------------------------------------------------------
# Vocabulário dos filtros — TaskFilters.jsx / useTasks.js
# ---------------------------------------------------------------------------

def test_ordenar_por_recente_e_aceito(cliente_logado: TestClient):
    """`useTasks.js` chama de `recente` o que a API chama de `criadoEm`.

    Os dois nomes valem, e isso é uma decisão: obrigar o cliente a traduzir o
    vocabulário dele para o nosso seria empurrar a tradução para quem tem menos
    condição de mantê-la.
    """
    criar_tarefa(cliente_logado, titulo="Primeira")
    criar_tarefa(cliente_logado, titulo="Segunda")

    resposta = cliente_logado.get("/tasks", params={"ordenarPor": "recente"})
    assert resposta.status_code == 200
    assert [t["titulo"] for t in resposta.json()] == ["Segunda", "Primeira"]


def test_sentinela_todas_vale_como_sem_filtro(cliente_logado: TestClient):
    """Os seletores do front começam em `todas` e mandam esse valor.

    Antes, `?status=todas` era recusado com 422 — o cliente teria de remover o
    parâmetro antes de cada chamada, o que é o tipo de exigência que gera
    código defensivo em todas as telas.
    """
    criar_tarefa(cliente_logado, titulo="Pendente")
    concluida = criar_tarefa(cliente_logado, titulo="Concluida")
    cliente_logado.patch(f"/tasks/{concluida['id']}", json={"status": "concluida"})

    resposta = cliente_logado.get(
        "/tasks", params={"status": "todas", "prioridade": "todas"}
    )
    assert resposta.status_code == 200
    assert len(resposta.json()) == 2


def test_filtro_enviado_vazio_vale_como_sem_filtro(cliente_logado: TestClient):
    """`?status=` tem o mesmo significado de não enviar o parâmetro.

    É o que um formulário HTML produz quando o campo fica em branco — e, sem
    isso, o cliente precisaria montar a *query string* condicionalmente.
    """
    criar_tarefa(cliente_logado)
    resposta = cliente_logado.get("/tasks?status=&prioridade=")
    assert resposta.status_code == 200
    assert len(resposta.json()) == 1


def test_valor_de_filtro_invalido_continua_sendo_recusado(
    cliente_logado: TestClient,
):
    """Aceitar a sentinela não é aceitar qualquer coisa.

    O par deste teste com os dois anteriores é o que define a fronteira:
    `todas` e `` passam, `inventado` não. Sem ele, "ser tolerante com o
    cliente" viraria "aceitar tudo em silêncio".
    """
    resposta = cliente_logado.get("/tasks", params={"status": "inventado"})
    assert resposta.status_code == 422


# ---------------------------------------------------------------------------
# Sentido natural da ordenação — a função ordenar() de useTasks.js
# ---------------------------------------------------------------------------

def test_ordem_natural_de_prazo_e_crescente(cliente_logado: TestClient):
    """Sem `ordem`, prazo ordena do mais próximo para o mais distante.

    É o que `ordenar(tasks, 'prazo')` faz no cliente. O padrão anterior era
    decrescente, que mostraria primeiro o que vence por último — tecnicamente
    defensável e praticamente inútil numa lista de tarefas.
    """
    hoje = date.today()
    criar_tarefa(
        cliente_logado, titulo="Distante", prazo=str(hoje + timedelta(days=30))
    )
    criar_tarefa(
        cliente_logado, titulo="Proxima", prazo=str(hoje + timedelta(days=1))
    )

    resposta = cliente_logado.get("/tasks", params={"ordenarPor": "prazo"})
    assert [t["titulo"] for t in resposta.json()] == ["Proxima", "Distante"]


def test_tarefa_sem_prazo_vai_para_o_fim_nos_dois_sentidos(
    cliente_logado: TestClient,
):
    """O `if (!a.prazo) return 1` do front manda a tarefa sem prazo para o fim.

    O resultado não pode depender do banco: o SQLite trata `NULL` como o menor
    valor de todos e o PostgreSQL o posiciona de forma diferente em cada
    sentido. Sem `NULLS LAST` explícito, este teste passaria em
    desenvolvimento e falharia em produção — a pior categoria de defeito.

    Por isso o laço roda os **dois** sentidos: é a ordenação decrescente que
    revela a diferença entre os bancos.
    """
    hoje = date.today()
    criar_tarefa(cliente_logado, titulo="Com prazo", prazo=str(hoje))
    criar_tarefa(cliente_logado, titulo="Sem prazo", prazo=None)

    for sentido in ("asc", "desc"):
        resposta = cliente_logado.get(
            "/tasks", params={"ordenarPor": "prazo", "ordem": sentido}
        )
        titulos = [t["titulo"] for t in resposta.json()]
        assert titulos[-1] == "Sem prazo", f"ordem={sentido} devolveu {titulos}"


def test_ordem_natural_de_prioridade_comeca_na_urgente(cliente_logado: TestClient):
    """Sem `ordem`, prioridade vai da mais urgente para a menos.

    É o `PESO_PRIORIDADE` do `useTasks.js`, em que urgente é 0.
    """
    for prioridade in ("baixa", "urgente", "media"):
        criar_tarefa(cliente_logado, titulo=prioridade, prioridade=prioridade)

    resposta = cliente_logado.get("/tasks", params={"ordenarPor": "prioridade"})
    assert [t["prioridade"] for t in resposta.json()] == ["urgente", "media", "baixa"]


def test_ordem_natural_de_criado_em_comeca_na_mais_recente(
    cliente_logado: TestClient,
):
    """O padrão `recente` do front: a criada por último aparece primeiro.

    Os três testes acima formam um conjunto: cada campo de ordenação tem um
    sentido natural **diferente**, e é a tabela `_ORDENS_NATURAIS` do
    `app/enums.py` que registra isso. Um padrão único para todos os campos é a
    simplificação que parece elegante e produz listas inúteis.
    """
    criar_tarefa(cliente_logado, titulo="Antiga")
    criar_tarefa(cliente_logado, titulo="Nova")

    resposta = cliente_logado.get("/tasks")
    assert [t["titulo"] for t in resposta.json()] == ["Nova", "Antiga"]


# ---------------------------------------------------------------------------
# Busca por título — o filtro de busca de useTasks.js
# ---------------------------------------------------------------------------

def test_busca_filtra_pelo_titulo_ignorando_maiusculas(cliente_logado: TestClient):
    """O front busca com `titulo.toLowerCase().includes(termo)`.

    Fazer isso no servidor é o que torna a busca correta junto com a paginação:
    filtrar no cliente só alcançaria a página já recebida.
    """
    criar_tarefa(cliente_logado, titulo="Revisar proposta do cliente")
    criar_tarefa(cliente_logado, titulo="Organizar planilha")

    resposta = cliente_logado.get("/tasks", params={"busca": "PROPOSTA"})
    assert [t["titulo"] for t in resposta.json()] == ["Revisar proposta do cliente"]


def test_busca_trata_curingas_do_sql_como_texto(cliente_logado: TestClient):
    """Procurar por `100%` não pode devolver tudo.

    `%` é o curinga de "qualquer sequência" no `LIKE`. Sem escapá-lo, este
    termo casaria com qualquer título — e o usuário veria a lista inteira
    aparecer quando quis filtrar.

    É o mesmo raciocínio da injeção de SQL, numa versão sem malícia: um
    caractere que o usuário digita como texto sendo interpretado como comando.
    """
    criar_tarefa(cliente_logado, titulo="Pagar 100% da fatura")
    criar_tarefa(cliente_logado, titulo="Revisar proposta")

    resposta = cliente_logado.get("/tasks", params={"busca": "100%"})
    assert [t["titulo"] for t in resposta.json()] == ["Pagar 100% da fatura"]

    # Um termo que é só o curinga também é literal: nenhum outro título tem `%`.
    resposta = cliente_logado.get("/tasks", params={"busca": "%"})
    assert [t["titulo"] for t in resposta.json()] == ["Pagar 100% da fatura"]


def test_busca_vazia_nao_filtra(cliente_logado: TestClient):
    """A busca do front só vale a partir de 3 letras; vazia, tudo passa."""
    criar_tarefa(cliente_logado)
    resposta = cliente_logado.get("/tasks", params={"busca": "   "})
    assert len(resposta.json()) == 1


# ---------------------------------------------------------------------------
# Total de registros — DashboardPage.jsx conta sobre a lista inteira
# ---------------------------------------------------------------------------

def test_total_vem_no_cabecalho_e_ignora_o_limite(cliente_logado: TestClient):
    """`X-Total-Count` diz quantas existem, não quantas vieram.

    O `DashboardPage.jsx` calcula total, pendentes e atrasadas a partir da
    lista que recebe. Com o limite padrão de 50 e nenhum total, os números
    ficariam silenciosamente errados para quem tem mais tarefas que isso — e
    "silenciosamente errado" é o pior resultado possível num painel.
    """
    for n in range(3):
        criar_tarefa(cliente_logado, titulo=f"Tarefa {n}")

    resposta = cliente_logado.get("/tasks", params={"limit": 2})
    assert len(resposta.json()) == 2
    assert resposta.headers["X-Total-Count"] == "3"


def test_total_respeita_os_filtros(cliente_logado: TestClient):
    """O total tem de contar a mesma coisa que a lista filtra.

    Um total correto sobre o conjunto errado é tão ruim quanto um total errado.
    """
    criar_tarefa(cliente_logado, titulo="Urgente", prioridade="urgente")
    criar_tarefa(cliente_logado, titulo="Baixa", prioridade="baixa")

    resposta = cliente_logado.get("/tasks", params={"prioridade": "urgente"})
    assert resposta.headers["X-Total-Count"] == "1"


def test_total_e_exposto_ao_navegador(cliente: TestClient):
    """O CORS precisa liberar a leitura do cabeçalho.

    Sem `expose_headers`, o cabeçalho chega na resposta mas o `fetch` do
    navegador devolve `null` ao tentar lê-lo — e o erro **não aparece na API**.
    O servidor responde certo, o cliente não consegue ler, e os logs do
    servidor não registram nada de anormal.

    É a categoria de defeito que só um teste de contrato encontra.
    """
    resposta = cliente.get("/", headers={"Origin": "http://localhost:5173"})
    expostos = resposta.headers.get("access-control-expose-headers", "")
    assert "X-Total-Count" in expostos


def test_cors_libera_o_cabecalho_authorization(cliente: TestClient):
    """O `preflight` precisa autorizar o cabeçalho que o cliente vai enviar.

    Sem isso o navegador bloqueia toda chamada autenticada antes de sair — e o
    erro aparece no console do navegador, não nos logs da API. É o primeiro
    problema que a Fase 9 encontraria, e está resolvido antes de começar.

    Note o método: `cliente.options(...)`. É a requisição que o navegador faz
    por conta própria, antes da requisição de verdade, e que nenhum outro teste
    da suíte exercita.
    """
    resposta = cliente.options(
        "/tasks",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )
    assert resposta.status_code == 200
    permitidos = resposta.headers.get("access-control-allow-headers", "").lower()
    assert "authorization" in permitidos


# ---------------------------------------------------------------------------
# Formato do erro — setErro(e.message) nos formulários do front
# ---------------------------------------------------------------------------

def test_erro_de_validacao_tem_detail_em_texto(cliente: TestClient):
    """`detail` é sempre uma frase, nunca uma lista de objetos.

    Os formulários do front mostram a mensagem com `setErro(e.message)`. Com o
    formato padrão do FastAPI — `detail` como lista de objetos —, a tela
    exibiria `[object Object]`.

    O `isinstance(corpo["detail"], str)` é o teste mais barato deste arquivo e
    um dos mais valiosos: ele trava o **tipo** do campo, que é o que quebra a
    integração sem quebrar nada no servidor.
    """
    resposta = cliente.post(
        "/usuarios", json={"nome": "A", "email": "nao-e-email", "senha": "123"}
    )
    assert resposta.status_code == 422
    corpo = resposta.json()
    assert isinstance(corpo["detail"], str)
    assert corpo["detail"].strip()


def test_erro_de_validacao_preserva_os_detalhes_em_erros(cliente: TestClient):
    """A lista original continua disponível, só não ocupa mais o `detail`.

    Era a objeção óbvia à decisão anterior — "e se alguém precisar dos
    detalhes?". A resposta foi mover, não remover.
    """
    resposta = cliente.post("/usuarios", json={"email": "nao-e-email"})
    corpo = resposta.json()
    assert isinstance(corpo["erros"], list)
    assert corpo["erros"]
    assert all("loc" in erro for erro in corpo["erros"])


def test_erro_de_negocio_tem_detail_em_texto(cliente: TestClient, usuario: dict):
    """Erro de domínio e erro de validação têm a mesma forma de `detail`.

    É o que permite ao cliente ter **um** tratamento de erro, e não um por
    categoria de falha do servidor.
    """
    resposta = cliente.post(
        "/usuarios",
        json={"nome": "Outra", "email": usuario["email"], "senha": "senha123"},
    )
    assert resposta.status_code == 409
    assert resposta.json()["detail"] == "E-mail já cadastrado."


def test_erro_de_autenticacao_tem_detail_em_texto(cliente: TestClient):
    """O 401 também precisa caber em `setErro(e.message)`."""
    resposta = cliente.get("/tasks")
    assert resposta.status_code == 401
    assert isinstance(resposta.json()["detail"], str)
    assert resposta.json()["detail"].strip()


def test_credencial_invalida_responde_401(cliente: TestClient, usuario: dict):
    """O front traduz este 401 no `null` que o `verificarCredenciais` devolve.

    Registrado como teste porque é o único ponto em que o contrato não é uma
    tradução direta: no mock, credencial errada não é exceção.
    """
    resposta = cliente.post(
        "/usuarios/login", json={"email": usuario["email"], "senha": "errada"}
    )
    assert resposta.status_code == 401


# ---------------------------------------------------------------------------
# Autenticação — o fluxo que o AuthContext.jsx precisa executar
# ---------------------------------------------------------------------------

def test_todos_os_endpoints_de_tarefa_exigem_token(cliente: TestClient):
    """Sem `Authorization`, nenhuma operação de tarefa passa.

    Este teste substitui um anterior, que registrava a decisão **oposta** — a
    API não exigia token justamente para não quebrar o front-end mockado.

    A inversão é o ponto, e com ela vem uma dívida registrada: **o front-end de
    hoje receberia 401 em todas as telas de tarefas**, porque não envia este
    cabeçalho. Fechar a falha de autorização foi considerado mais importante do
    que manter as duas pontas em sincronia, e a atualização do cliente ficou
    para a Fase 9 do roteiro dele.

    Guarde o formato deste teste: ele verifica os cinco endpoints de uma vez,
    comparando a **lista** de códigos. Um endpoint novo que esquecesse a
    autenticação não apareceria aqui — apareceria no
    `test_openapi_expoe_os_sete_endpoints`, do Dia 5, que conta as rotas. Os
    dois juntos fecham o cerco.
    """
    chamadas = [
        cliente.get("/tasks"),
        cliente.post("/tasks", json={"titulo": "X"}),
        cliente.patch("/tasks/1", json={"titulo": "X"}),
        cliente.delete("/tasks/1"),
        cliente.get("/usuarios/eu"),
    ]
    assert [c.status_code for c in chamadas] == [401, 401, 401, 401, 401]


def test_cadastro_e_login_continuam_publicos(cliente: TestClient):
    """Os dois únicos endpoints que não podem exigir token.

    Não há como pedir credencial de quem está criando a conta ou tentando
    entrar nela — é o `CadastroForm.jsx` e o `LoginForm.jsx` chamando a API
    antes de existir qualquer sessão.

    O teste existe como contrapeso ao anterior: sem ele, "proteger tudo"
    passaria na suíte e deixaria o sistema sem porta de entrada.
    """
    cadastro = cliente.post(
        "/usuarios",
        json={"nome": "Carla", "email": "carla@exemplo.com", "senha": "senha123"},
    )
    assert cadastro.status_code == 201

    login = cliente.post(
        "/usuarios/login",
        json={"email": "carla@exemplo.com", "senha": "senha123"},
    )
    assert login.status_code == 200


def test_fluxo_completo_que_o_front_vai_executar(cliente: TestClient):
    """Cadastrar, usar o token, reabrir o app e recuperar a sessão.

    É a sequência que o `AuthContext` vai seguir depois da Fase 9: `cadastrar`
    guarda o token, as telas usam a API com ele, e ao reabrir o aplicativo o
    `hidratar` pergunta em `/usuarios/eu` de quem é o token guardado.

    Verificar isso agora, antes de o cliente existir, é o que garante que a
    integração encontre a API pronta para o fluxo de que ela precisa.

    É também o único teste da suíte inteira que percorre um **cenário de uso**
    de ponta a ponta, em vez de um comportamento isolado. Vale um por suíte: é
    caro, lento e, quando falha, não diz onde — mas é o único que prova que as
    peças se encaixam na ordem em que alguém vai usá-las.
    """
    sessao = cliente.post(
        "/usuarios",
        json={"nome": "Davi", "email": "davi@exemplo.com", "senha": "senha123"},
    ).json()
    autorizacao = {"Authorization": f"Bearer {sessao['accessToken']}"}

    criada = cliente.post(
        "/tasks", json={"titulo": "Primeira tarefa"}, headers=autorizacao
    )
    assert criada.status_code == 201

    # "Reabrir o aplicativo": só o token foi guardado, o usuário é rebuscado.
    conta = cliente.get("/usuarios/eu", headers=autorizacao)
    assert conta.status_code == 200
    assert conta.json() == sessao["usuario"]

    minhas = cliente.get("/tasks", headers=autorizacao)
    assert [t["titulo"] for t in minhas.json()] == ["Primeira tarefa"]


# ---------------------------------------------------------------------------
# Mensagens em português — a interface inteira do front-end é em pt-BR
# ---------------------------------------------------------------------------

def test_campo_obrigatorio_em_portugues(cliente: TestClient):
    """A mensagem chega pronta para ser exibida, sem tradução no cliente."""
    resposta = cliente.post("/usuarios", json={})
    assert resposta.status_code == 422
    assert "campo obrigatório" in resposta.json()["detail"]


def test_tamanho_minimo_cita_o_numero(cliente: TestClient):
    """A mensagem diz quantos caracteres faltam, não apenas que está curto.

    E diz os **dois** campos de uma vez: um formulário que mostra um erro por
    submissão obriga a tentar quatro vezes para descobrir quatro problemas.
    """
    resposta = cliente.post(
        "/usuarios", json={"nome": "A", "email": "ana@exemplo.com", "senha": "123"}
    )
    detalhe = resposta.json()["detail"]
    assert "nome: deve ter no mínimo 2 caracteres." in detalhe
    assert "senha: deve ter no mínimo 6 caracteres." in detalhe


def test_email_invalido_em_portugues(cliente: TestClient):
    resposta = cliente.post(
        "/usuarios", json={"nome": "Ana", "email": "nao-e-email", "senha": "senha123"}
    )
    assert "e-mail inválido" in resposta.json()["detail"]


def test_valor_de_enum_invalido_lista_os_aceitos(cliente_logado: TestClient):
    """Quem recebeu o erro precisa saber o que mandar em vez disso.

    "Valor inválido" obriga a procurar a documentação. "Aceitos: baixa, media,
    alta ou urgente" resolve na própria mensagem.
    """
    resposta = cliente_logado.post(
        "/tasks", json={"titulo": "X", "prioridade": "altissima"}
    )
    assert resposta.json()["detail"] == (
        "prioridade: valor inválido. Aceitos: baixa, media, alta ou urgente."
    )


def test_data_malformada_informa_o_formato(cliente_logado: TestClient):
    """O erro mais comum de integração: data em formato brasileiro."""
    resposta = cliente_logado.post(
        "/tasks", json={"titulo": "X", "prazo": "15/03/2026"}
    )
    assert resposta.json()["detail"] == (
        "prazo: deve ser uma data no formato AAAA-MM-DD."
    )


def test_mensagem_usa_o_nome_publico_do_campo(cliente_logado: TestClient):
    """O cliente envia `prazoAte`; a mensagem não pode falar de `prazo_ate`.

    É o último fio solto da tradução de nomes na borda: o corpo e os parâmetros
    já estavam em camelCase, e as **mensagens de erro** falavam o nome interno.
    Quem integra procuraria por um campo que não existe no lado dele.
    """
    resposta = cliente_logado.get("/tasks?prazoAte=15/03/2026")
    detalhe = resposta.json()["detail"]
    assert detalhe.startswith("prazoAte:"), detalhe
    assert "prazo_ate" not in detalhe
