# Packs de tecnologia

Instale somente as tecnologias do produto. Cada pack acrescenta uma Skill com dependência da Skill security. O instalador preserva os pacotes nas atualizações. Instalar um pack disponibiliza o conhecimento. Selecione a Skill explicitamente ou em context.routing de HARNESS.json.

```sh
python scripts/my_sdd.py init ../app --stack node-express --stack postgresql --stack redis
cd ../app
python .agents/harness/harness.py context --kind bugfix --skill postgresql-security --task "corrigir autorização" --emit
```

| Argumento de --stack | Skill | Verificação principal |
|---|---|---|
| node-express | node-express-security | Ordem dos middlewares, proxy e identidade |
| postgresql | postgresql-security | SQL parametrizado, papéis e isolamento com pool |
| redis | redis-security | ACL, expiração e concorrência |
| supabase | supabase-security | Grants, RLS e armazenamento |
| wasp | wasp-security | Controle nas operações e configuração de produção |
| python-fastapi | python-fastapi-security | Dependências, validação e serialização |

```mermaid
flowchart LR
    P["Pack instalado"] --> S["Skill da tecnologia"]
    S --> B["security"]
    B --> R["Referências de risco"]
    R --> T["Testes do projeto"]
```

Cada consumidor configura testes do seu ambiente. A seleção apenas do pack necessário evita enviar as demais implementações ao modelo. Consulte o [guia do Harness](../../.agents/harness/README.md).
