# Backend — Todo List API

API criada com FastAPI, SQLAlchemy, SQLite e PostgreSQL.

## Instalação (Windows PowerShell)

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Acesse `http://localhost:8000/docs` para consultar e testar os endpoints.

## Testes

```powershell
pytest
```

A suíte utiliza SQLite em memória. Ela não apaga nem altera o banco de desenvolvimento.

## Estrutura

- `app/config.py`: configurações e URL do banco.
- `app/database.py`: conexão e sessões do banco.
- `app/models.py`: entidades do domínio.
- `app/repositories.py`: acesso aos dados.
- `app/services.py`: regras de aplicação.
- `app/routers/`: endpoints HTTP.
- `tests/`: testes unitários, de integração e da API.

O arquivo `.env` é criado localmente a partir de `.env.example` e não deve ser enviado ao Git.
