# my-SDD 0.3.0

Framework em Python para desenvolver com especificações, skills e um Harness de testes e evidências. Requer Python 3.10+ e Git. A instalação básica usa só a biblioteca padrão.

## Início rápido

```sh
git clone https://github.com/Suderland/my-SDD.git
cd my-SDD
python scripts/my_sdd.py init ../meu-projeto --planning
python scripts/my_sdd.py status ../meu-projeto
cd ../meu-projeto
python scripts/project.py status
```

Use `--backend`, `--frontend` e `--llm-native` conforme necessário. Para atualizar um projeto existente, execute na raiz do framework `python scripts/my_sdd.py update ../meu-projeto --planning`. Sem a opção, um novo projeto recebe o núcleo tradicional. Para testar este repositório, execute `python scripts/validate_repo.py`, `python -m unittest discover -s tests` e `python scripts/mutation_check.py`.

## Planejamento opcional

No projeto instalado, `REQUIREMENTS.md` descreve a intenção. `.agents/specs/roadmap.json` define ordem, pontos e vínculos. `STATE.json` registra a execução. `ROADMAP.md` é regenerado pelo Harness ao transicionar ou verificar um requisito. A CI deve executar as duas auditorias abaixo. Consulte [o catálogo deste framework](REQUIREMENTS.md) e [o exemplo de roteiro](ROADMAP.md).

```sh
python scripts/project.py status
python scripts/project.py sprint current
python scripts/project.py sprint S01
python scripts/project.py next
python scripts/project.py blockers
python scripts/update_roadmap.py
python scripts/project.py audit
python .agents/harness/harness.py audit --strict
```

**Para incluir um requisito**, crie a feature com SPEC, PLAN, TASKS e STATE seguindo [o ciclo de especificação](docs/SPEC-LIFECYCLE.md). Use IDs técnicos únicos em todo o projeto. Em REQUIREMENTS.md abra uma seção `### RF-01` seguida do texto com o identificador técnico `REQ-001`. Reserve os títulos de terceiro nível com uma única palavra para essas referências. No plano, use este formato mínimo.

```json
{
  "title": "Entregas",
  "sprints": [{"id":"S01","phase":"MVP","title":"Cadastro","release":"0.1"}],
  "items": [{"id":"REQ-001","ref":"RF-01","title":"Validar cadastro","sprint":"S01","priority":"P0","points":3,"depends":[]}],
  "notes": ["Critérios de publicação aprovados pelo responsável."],
  "debt": [{"origin":"Piloto","id":"REQ-001","risk":"Campos incompletos"}]
}
```

Opcionalmente, informe `weights` como objeto de pesos inteiros positivos somando 100 e `scores` em cada item como lista de notas de 1 a 5 na mesma ordem. A nota informa a decisão, sem substituir prioridade e dependências.

A ordem das sprints é a do arquivo. A primeira com trabalho aberto e não adiado é a atual. Dentro dela, `next` prioriza itens em validação, depois os iniciados e depois os pendentes, por P0 a P3 e ordem de cadastro. Uma dependência precisa estar verificada para liberar a sugestão. Dependências e prioridades orientam a sequência. A autorização de execução continua no Harness. Para retirar uma demonstração do total principal, use `"separate": true` na sprint. Use pontos inteiros positivos. Dependências referenciam IDs técnicos. Adiados permanecem no denominador e cancelados saem dele.

Execute `python scripts/update_roadmap.py` e confira `python scripts/project.py audit`. A atualização preserva os arquivos de requisitos e configuração existentes. Se já houver um ROADMAP.md manual, arquive-o antes de ativar o pacote. Em projetos com features existentes, faça o mapeamento antes da primeira transição com planejamento ativo. A pasta de modelos é [packs/planning](packs/planning/). O instalador não copia o backlog do framework.

## Como executar uma entrega

Na raiz do projeto, revise os comandos de teste em `.agents/specs/HARNESS.json`. Vincule um aceite específico a cada requisito. Substitua DEMO e REQ-001 pelos identificadores da tarefa liberada. O último comando executa programas do projeto, portanto revise-os antes de declarar confiança.

```sh
python .agents/harness/harness.py context --feature DEMO --kind new_feature --emit
python .agents/harness/harness.py transition DEMO REQ-001 in_progress --kind new_feature
# Escreva o teste que falha, implemente e valide.
python .agents/harness/harness.py transition DEMO REQ-001 implemented
python .agents/harness/harness.py verify DEMO REQ-001 --trust-project-tools
```

Para detalhes, consulte o [guia de engenharia](docs/GUIA.md), o [Harness](.agents/harness/README.md) e o [catálogo de competências](docs/SKILL-CATALOG.md).
