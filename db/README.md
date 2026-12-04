# db/

Acesso ao PostgreSQL compartilhado e adaptadores de conhecimento.

- **Entra:** `get_postgres_db()` e adaptadores com ids distintos.
- **Não entra:** um segundo banco por agente, migrações de domínio, strings de conexão com senha.
