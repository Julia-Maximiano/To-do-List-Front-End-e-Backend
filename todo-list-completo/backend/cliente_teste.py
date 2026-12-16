"""Consome a Todo List API e aplica sobre a resposta os algoritmos da Aula 21.

Com a API passando a exigir autenticação, o script ganhou um passo antes de
tudo: entrar. É o mesmo que qualquer cliente real faz — obter o token no login
e enviá-lo em cada chamada seguinte.
"""

import sys
import time
from datetime import date

import requests

BASE_URL = "http://localhost:8000"

#: Credenciais da conta usada para a demonstração. Precisam existir na API —
#: cadastre-as pelo `/docs` ou deixe o script criá-las na primeira execução.
EMAIL = "ana@exemplo.com"
SENHA = "senha123"


def entrar(email: str, senha: str) -> str:
    """Autentica e devolve o token de acesso.

    Cadastra a conta se ela ainda não existir, para que o script funcione em
    uma API recém-criada sem exigir preparação manual.

    Raises:
        requests.HTTPError: se a API responder com erro não previsto.
    """
    resposta = requests.post(
        f"{BASE_URL}/usuarios/login",
        json={"email": email, "senha": senha},
        timeout=10,
    )

    if resposta.status_code == 401:
        print(f"Conta {email} não encontrada; cadastrando...")
        resposta = requests.post(
            f"{BASE_URL}/usuarios",
            json={"nome": "Ana Souza", "email": email, "senha": senha},
            timeout=10,
        )

    resposta.raise_for_status()
    return resposta.json()["accessToken"]


def buscar_tarefas(token: str) -> list[dict]:
    """Busca as tarefas do usuário autenticado.

    Não recebe mais o id do usuário: quem diz à API de quem são as tarefas é o
    token. O parâmetro `usuarioId` saiu do contrato justamente para que não
    exista como pedir as tarefas de outra pessoa.

    Raises:
        requests.HTTPError: Se a API responder com erro.
    """
    resposta = requests.get(
        f"{BASE_URL}/tasks",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": 200},
        timeout=10,
    )
    resposta.raise_for_status()
    return resposta.json()


def insertion_sort(tarefas: list[dict], campo: str) -> list[dict]:
    """Ordena a lista pelo campo informado — Insertion Sort, Aula 21."""
    lista = tarefas.copy()
    for i in range(1, len(lista)):
        atual = lista[i]
        j = i - 1
        while j >= 0 and str(lista[j][campo]) > str(atual[campo]):
            lista[j + 1] = lista[j]
            j -= 1
        lista[j + 1] = atual
    return lista


def busca_binaria(tarefas_ordenadas: list[dict], id_procurado: int) -> int:
    """Busca uma tarefa por id em lista ordenada. Retorna o índice ou -1."""
    inicio, fim = 0, len(tarefas_ordenadas) - 1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        if tarefas_ordenadas[meio]["id"] == id_procurado:
            return meio
        if tarefas_ordenadas[meio]["id"] < id_procurado:
            inicio = meio + 1
        else:
            fim = meio - 1
    return -1


def contar_concluidas(tarefas: list[dict]) -> int:
    """Conta recursivamente quantas tarefas estão concluídas."""
    if not tarefas:
        return 0
    primeira = 1 if tarefas[0]["status"] == "concluida" else 0
    return primeira + contar_concluidas(tarefas[1:])


if __name__ == "__main__":
    try:
        token = entrar(EMAIL, SENHA)
    except requests.ConnectionError:
        print(f"Não foi possível falar com a API em {BASE_URL}.")
        print("Suba o servidor com: uvicorn app.main:app --reload")
        sys.exit(1)

    print(f"Autenticado como {EMAIL}.\n")

    tarefas = buscar_tarefas(token)
    print(f"{len(tarefas)} tarefas recebidas da API.\n")

    if not tarefas:
        print("Nenhuma tarefa cadastrada — crie algumas pelo /docs e rode de novo.")
        sys.exit(0)

    inicio = time.perf_counter()
    por_titulo = insertion_sort(tarefas, "titulo")
    tempo_manual = time.perf_counter() - inicio

    inicio = time.perf_counter()
    por_titulo_python = sorted(tarefas, key=lambda t: t["titulo"])
    tempo_sorted = time.perf_counter() - inicio

    print(f"Insertion Sort manual: {tempo_manual:.6f}s")
    print(f"sorted() do Python:    {tempo_sorted:.6f}s\n")

    por_id = sorted(tarefas, key=lambda t: t["id"])
    procurado = por_id[len(por_id) // 2]["id"]
    indice = busca_binaria(por_id, id_procurado=procurado)
    print(f"Busca binária pelo id {procurado}: índice {indice}\n")

    print(f"Concluídas (recursivo): {contar_concluidas(tarefas)}")

    # Tarefas atrasadas: prazo vencido e ainda não concluídas
    hoje = date.today().isoformat()
    atrasadas = []
    for t in tarefas:
        if t["prazo"] and t["prazo"] < hoje and t["status"] != "concluida":
            atrasadas.append(t)
    print(f"Atrasadas: {len(atrasadas)}")
    for t in atrasadas:
        print(f"  - [{t['prioridade']:>7}] {t['titulo']} (venceu em {t['prazo']})")
