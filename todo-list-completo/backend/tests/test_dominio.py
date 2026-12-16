"""Testes do domínio, sem banco e sem HTTP.

Estes testes exercitam as regras de negócio diretamente nos objetos. São os
mais rápidos e os mais valiosos da suíte: falham exatamente onde a regra está
escrita, sem passar por rota nem por conexão.

Começado no Dia 1 com `assert` sozinho, o arquivo fica completo hoje, com dois
recursos novos: `pytest.raises`, para verificar que uma operação proibida é
recusada, e `@pytest.mark.parametrize`, para rodar o mesmo teste sobre um
conjunto de entradas.
"""

from datetime import date, datetime, timedelta

import pytest

from app.enums import PrioridadeTarefa, StatusTarefa
from app.exceptions import TituloObrigatorio, ValorInvalido
from app.models import Tarefa, Usuario
from tests.conftest import HashFake


def nova_tarefa(**ajustes) -> Tarefa:
    """Cria uma tarefa válida, permitindo sobrescrever campos pontualmente.

    Esta função não é um teste — é uma **fábrica**. Ela existe porque, sem
    ela, cada teste repetiria `Tarefa(usuario_id=1, titulo="...")` e um campo
    novo obrigatório na entidade obrigaria a alterar todos eles.
    """
    dados = {"usuario_id": 1, "titulo": "Estudar orientação a objetos"}
    dados.update(ajustes)
    return Tarefa(**dados)


def novo_usuario(**ajustes) -> Usuario:
    """Cria um usuário válido, permitindo sobrescrever campos pontualmente."""
    dados = {"nome": "Ana Souza", "email": "ana@exemplo.com"}
    dados.update(ajustes)
    return Usuario(**dados)


# ------------------------------------------------------- RN-02: nasce pendente

def test_tarefa_nasce_pendente_e_sem_data_de_conclusao():
    tarefa = nova_tarefa()
    assert tarefa.status is StatusTarefa.PENDENTE
    assert tarefa.concluido_em is None


def test_construtor_nao_aceita_status_como_parametro():
    """Não existe forma de criar uma tarefa já concluída (RN-02)."""
    with pytest.raises(TypeError):
        Tarefa(usuario_id=1, titulo="X", status=StatusTarefa.CONCLUIDA)


# ------------------------------------------- RN-03: gestão da data de conclusão

def test_concluir_registra_a_data():
    tarefa = nova_tarefa()
    tarefa.concluir()
    assert tarefa.status is StatusTarefa.CONCLUIDA
    assert tarefa.concluido_em is not None


def test_reabrir_apaga_a_data():
    tarefa = nova_tarefa()
    tarefa.concluir()
    tarefa.reabrir()
    assert tarefa.status is StatusTarefa.PENDENTE
    assert tarefa.concluido_em is None


def test_concluir_tarefa_ja_concluida_preserva_a_data_original():
    """O caso que mais reprova implementações ingênuas da RN-03."""
    original = datetime(2026, 1, 10, 9, 0, 0)
    tarefa = nova_tarefa()
    tarefa.concluir(agora=original)
    tarefa.concluir(agora=datetime(2026, 3, 1, 15, 30, 0))
    assert tarefa.concluido_em == original


def test_editar_outro_campo_nao_mexe_na_data_de_conclusao():
    tarefa = nova_tarefa()
    tarefa.concluir(agora=datetime(2026, 1, 10, 9, 0, 0))
    antes = tarefa.concluido_em
    tarefa.titulo = "Título novo"
    assert tarefa.concluido_em == antes


def test_status_e_somente_leitura():
    """A única porta para mudar o status são `concluir` e `reabrir`."""
    tarefa = nova_tarefa()
    with pytest.raises(AttributeError):
        tarefa.status = StatusTarefa.CONCLUIDA


def test_definir_status_encaminha_para_a_operacao_correta():
    tarefa = nova_tarefa()
    tarefa.definir_status("concluida")
    assert tarefa.concluido_em is not None
    tarefa.definir_status(StatusTarefa.PENDENTE)
    assert tarefa.concluido_em is None


# ------------------------------------------------------------------ validações

@pytest.mark.parametrize("titulo_invalido", ["", "   "])
def test_titulo_vazio_e_recusado(titulo_invalido):
    with pytest.raises(TituloObrigatorio):
        nova_tarefa(titulo=titulo_invalido)


def test_titulo_e_gravado_sem_espacos_nas_pontas():
    assert nova_tarefa(titulo="  Revisar  ").titulo == "Revisar"


def test_prioridade_invalida_e_recusada():
    with pytest.raises(ValorInvalido):
        nova_tarefa(prioridade="altissima")


def test_prioridade_aceita_enum_e_texto():
    assert nova_tarefa(prioridade=PrioridadeTarefa.ALTA).prioridade == "alta"
    assert nova_tarefa(prioridade="urgente").prioridade == "urgente"


# --------------------------------------------------------------- comportamento

def test_tarefa_sem_prazo_nunca_esta_atrasada():
    assert nova_tarefa(prazo=None).esta_atrasada() is False


def test_tarefa_com_prazo_vencido_e_pendente_esta_atrasada():
    ontem = date.today() - timedelta(days=1)
    assert nova_tarefa(prazo=ontem).esta_atrasada() is True


def test_tarefa_concluida_nao_esta_atrasada_mesmo_com_prazo_vencido():
    tarefa = nova_tarefa(prazo=date.today() - timedelta(days=5))
    tarefa.concluir()
    assert tarefa.esta_atrasada() is False


def test_pertence_a():
    tarefa = nova_tarefa(usuario_id=7)
    assert tarefa.pertence_a(7) is True
    assert tarefa.pertence_a(8) is False


def test_ordem_das_prioridades_vai_da_mais_urgente_para_a_menos():
    """Ordenar pelo texto daria "alta, baixa, media, urgente".

    O peso existe para que a ordenação siga o que o usuário espera, e não o
    alfabeto. Este teste trava essa expectativa.
    """
    pesos = [p.peso for p in (
        PrioridadeTarefa.URGENTE,
        PrioridadeTarefa.ALTA,
        PrioridadeTarefa.MEDIA,
        PrioridadeTarefa.BAIXA,
    )]
    assert pesos == sorted(pesos)


# ------------------------------------------------------- RN-01: o e-mail único

def test_email_e_normalizado_na_criacao():
    assert novo_usuario(email="  ANA@Exemplo.COM ").email == "ana@exemplo.com"


@pytest.mark.parametrize(
    "informado, esperado",
    [
        ("ana@exemplo.com", "ana@exemplo.com"),
        ("ANA@EXEMPLO.COM", "ana@exemplo.com"),
        ("  ana@exemplo.com  ", "ana@exemplo.com"),
        ("Ana@Exemplo.Com\n", "ana@exemplo.com"),
    ],
)
def test_normalizar_email_padroniza_espacos_e_maiusculas(informado, esperado):
    """A RN-01 só se sustenta se a comparação for feita sobre a forma
    normalizada: sem isso, `ANA@...` e `ana@...` seriam dois cadastros."""
    assert Usuario.normalizar_email(informado) == esperado


# ----------------------------------------------------------- o nome do usuário

@pytest.mark.parametrize("nome_invalido", ["", "   ", "\t", "\n"])
def test_nome_vazio_e_recusado(nome_invalido):
    with pytest.raises(ValorInvalido):
        novo_usuario(nome=nome_invalido)


def test_nome_e_gravado_sem_espacos_nas_pontas():
    assert novo_usuario(nome="  Ana Souza  ").nome == "Ana Souza"


def test_nome_invalido_e_recusado_tambem_depois_da_criacao():
    """A validação não vale só no construtor.

    É o que diferencia `@validates` de uma checagem feita dentro do `__init__`:
    a regra passa a valer em qualquer atribuição, em qualquer lugar do sistema.
    """
    usuario = novo_usuario()
    with pytest.raises(ValorInvalido):
        usuario.nome = "   "


# ------------------------------------------------- o contrato do construtor

def test_construtor_exige_argumentos_nomeados():
    """`Usuario("Ana", "ana@exemplo.com")` é erro, e de propósito: nome e
    e-mail são os dois texto, e uma troca entre eles não seria pega por
    nenhuma verificação de tipo."""
    with pytest.raises(TypeError):
        Usuario("Ana Souza", "ana@exemplo.com")


def test_construtor_nao_aceita_senha():
    """A senha não tem como entrar sem passar pelo hash.

    Este teste protege uma decisão de projeto, não um cálculo. Se alguém
    acrescentar `senha` ao construtor por conveniência, a suíte avisa.
    """
    with pytest.raises(TypeError):
        Usuario(nome="Ana", email="ana@exemplo.com", senha="senha123")


# ------------------------------------------------------------ RN-05: a senha

def test_a_senha_nao_fica_guardada_em_atributo_algum():
    """O texto puro é usado dentro de `definir_senha` e descartado.

    O que se verifica aqui é que ele não sobrou em nenhum atributo do objeto.
    Que o *hash* não revela a senha é outra garantia, e ela depende do
    algoritmo de verdade — está em `test_seguranca.py`, porque o `HashFake`
    embute a senha no resultado de propósito, para ser legível.
    """
    usuario = novo_usuario()
    usuario.definir_senha("senha123", HashFake())
    assert not hasattr(usuario, "senha")
    assert usuario._senha_hash != "senha123"


def test_senha_correta_confere():
    hasher = HashFake()
    usuario = novo_usuario()
    usuario.definir_senha("senha123", hasher)
    assert usuario.senha_confere("senha123", hasher) is True


def test_senha_errada_nao_confere():
    hasher = HashFake()
    usuario = novo_usuario()
    usuario.definir_senha("senha123", hasher)
    assert usuario.senha_confere("errada", hasher) is False


def test_definir_senha_de_novo_substitui_a_anterior():
    hasher = HashFake()
    usuario = novo_usuario()
    usuario.definir_senha("antiga", hasher)
    usuario.definir_senha("nova", hasher)
    assert usuario.senha_confere("nova", hasher) is True
    assert usuario.senha_confere("antiga", hasher) is False


def test_repr_nao_expoe_o_hash_da_senha():
    """Um `print` de objeto não deve despejar credencial em log."""
    usuario = novo_usuario()
    usuario.definir_senha("senha123", HashFake())
    assert "senha123" not in repr(usuario)
    assert "fake$" not in repr(usuario)


# --------------------------------------------- o usuário e as suas tarefas

def test_tarefas_pendentes_filtra_as_concluidas():
    usuario = Usuario(nome="Ana", email="ana@exemplo.com")
    pendente = nova_tarefa(titulo="Pendente")
    concluida = nova_tarefa(titulo="Concluída")
    concluida.concluir()
    usuario.tarefas = [pendente, concluida]
    assert usuario.tarefas_pendentes() == [pendente]
