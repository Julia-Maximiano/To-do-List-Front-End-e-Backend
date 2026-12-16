# Este arquivo, mesmo vazio, é o que transforma a pasta `tests/` em um pacote
# Python. Sem ele, `from app.models import Tarefa` dentro de um teste pode não
# encontrar o pacote `app` — porque o pytest decide o que colocar no caminho de
# importação a partir de onde os pacotes começam e terminam.
