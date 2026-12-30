# my-SDD 0.8.0

O **my-SDD** organiza o trabalho de agentes de programação a partir de requisitos verificáveis. Em *Spec-Driven Development* (SDD), a equipe registra o comportamento esperado e os critérios de aceite antes da implementação. O **Development Harness** é o programa Python que seleciona documentos, controla transições, executa testes configurados e registra o resultado.

Imagine um pedido de correção de autorização. O agente precisa reproduzir a falha e provar que um usuário não consegue alterar os dados de outro. O my-SDD preserva a rota de correção de bug, acrescenta a referência de autorização e exige uma verificação de segurança para concluir o requisito.

[Consultar todos os comandos](#referência-de-comandos) · [Instalar o my-SDD](#início-rápido) · [Executar uma entrega](#como-executar-uma-entrega)

## Responsabilidade de cada documento

| Documento | Responsabilidade |
|---|---|
| AGENTS.md | Orienta o agente, define prioridades e limites de atuação. |
| PRODUCT.md | Define público, problema, escopo e resultados esperados do produto. |
| BUSINESS_RULES.md | Centraliza decisões de comportamento por ID, revisão, situação e risco. |
| SECURITY.md | Registra políticas e controles de segurança locais. |
| REQUIREMENTS.md | Organiza capacidades, referências funcionais e critérios de aceite. |
| SPEC.md | Delimita a funcionalidade e vincula requisitos às regras por ID. |
| PLAN.md | Descreve a solução técnica, dependências, riscos e validação. |
| TASKS.md | Divide o trabalho em tarefas rastreáveis por requisito. |
| STATE.json | Mantém o estado e os vínculos com recibos gerados pelo Harness. |
| HARNESS.json | Configura comandos, escopo de fontes e verificações de aceite. |
| roadmap.json e ROADMAP.md | O primeiro organiza as entregas. O segundo apresenta o progresso gerado. |
| verification/&lt;ID&gt;.json | Registra observações e revisões por regra antes da verificação. |

As Specs do produto ficam em `.agents/specs/`. Para começar, copie os [modelos](.agents/skills/spec-lifecycle/assets/) que se aplicam ao produto. Consulte o [guia de regras](.agents/harness/README.md#regras-de-negócio) e o [exemplo do framework](.agents/specs/BUSINESS_RULES.md).

## Arquitetura

```mermaid
flowchart TD
    U["Pedido + AGENTS.md"] --> C["Harness · tarefa, fase e risco"]
    I["Índices e metadados das Skills"] --> C
    S["Specs · critérios, tarefas e estado"] --> C
    P["HARNESS.json · política e comandos"] --> C
    C --> M["Manifesto · arquivos, hashes e orçamento"]
    M -->|emit| A["Agente lê o contexto e altera código e testes"]
    A --> G{"Verificação do requisito"}
    P --> G
    R["Relatório e checagens de segurança, se aplicáveis"] --> G
    G -->|Falha| F["Mantém pendência e informa o motivo"]
    F --> A
    G -->|Sucesso| E["Recibo + STATE.json"]
    E --> X["Índice de progresso e ROADMAP.md opcional"]
```

| Componente | Decisão que resolve | Benefício técnico |
|---|---|---|
| [AGENTS.md](AGENTS.md) | Que regras o agente deve seguir? | Um contrato compartilhado entre sessões e editores |
| [Skills](.agents/skills/INDEX.md) | Como executar a tarefa? | Procedimentos reutilizáveis, com detalhes sob demanda |
| [Specs](.agents/INDEX.md) | Qual comportamento precisa ser entregue? | Cada requisito aponta para tarefas, critérios e evidências |
| [Harness](.agents/harness/README.md) | O que foi executado e com qual resultado? | Detecta comandos ausentes, falhas, mudanças de fontes e inconsistência de evidências |
| [Planejamento](ROADMAP.md) | O que está liberado para trabalhar? | Dependências e prioridades orientam a próxima entrega |

Python 3.10+ e Git. A instalação básica usa apenas a biblioteca padrão. O núcleo não requer chave de provedor de IA.

## Como escolher o nível de entrevista

Antes de programar, o agente consulta as Specs, regras, testes e código. A [Skill de descoberta](.agents/skills/requirements-discovery/SKILL.md) orienta a conversa. O Harness seleciona o contexto e registra o modo no manifesto e no início do trabalho.

| Decisões pendentes após a leitura | Modo | Exemplo de pedido ao agente |
|---|---|---|
| Nenhuma relevante | `direct` | `/direct Corrija o cálculo conforme a regra vigente.` |
| Uma dúvida delimitada | `clarify` | `/clarify Defina comigo se o convite exige login.` |
| Várias decisões interdependentes | `grill-me` | `/grill-me Vamos definir os métodos de valuation e os critérios de aceite.` |

Os prefixos são convenções de texto no início do pedido. Não exigem um comando nativo do editor. Em modo automático, o agente informa a incerteza ao CLI após a análise. O CLI sozinho não entrevista o usuário.

```sh
python .agents/harness/harness.py context --kind bugfix --uncertainty broad --emit
python .agents/harness/harness.py context --kind new_feature --mode direct
python .agents/harness/harness.py context --task "/grill-me Criar carteira" --emit
```

Use as mesmas opções em `transition` ao iniciar o requisito. A prioridade é modo explícito, prefixo, avaliação de incerteza (`none`, `focused`, `broad`) e por fim rota da fase. Sem avaliação, uma rota que inclui a Skill sugere `clarify`, as demais sugerem `direct`. Reavalie a sugestão após consultar o projeto. O modo direto preserva controles e aprovações. Se faltar decisão indispensável, o agente informa o impedimento.

## Economia de contexto

O seletor lê os metadados das Skills localmente. Só devolve os corpos dos documentos escolhidos quando recebe `--emit`. Uma tarefa de documentação, por exemplo, seleciona `documentation` e `verification`. As referências de banco de dados ficam fora da saída até serem necessárias.

<!-- benchmark-start -->
| Tarefa | Todas as Skills do núcleo | Seleção por tipo | Redução por tipo | Apenas fase de implementação |
|---|---:|---:|---:|---:|
| Correção de bug | 12193 | 6250 | 48,7% | 5141 |
| Nova funcionalidade | 12193 | 8967 | 26,5% | 4653 |
| Documentação | 12193 | 4793 | 60,7% | 3684 |
<!-- benchmark-end -->

Reproduza com `python scripts/context_benchmark.py` na raiz do framework. A base inclui o contrato, o índice de progresso e os 11 arquivos SKILL.md do núcleo. A mesma tarefa é comparada sem uma feature, sem riscos adicionais e sem reaproveitar hashes. A última coluna mede apenas uma fase. Somar chamadas de várias fases sem reaproveitamento pode aumentar o total.

O cálculo usa bytes UTF-8, caminho e 32 bytes de margem por documento, divididos por três e arredondados para cima. São estimativas do conteúdo selecionado. A saída JSON, o código, o histórico da conversa, as ferramentas e o tokenizer do modelo mudam o custo real. O CLI não intercepta leituras do editor nem remove conteúdo já enviado.

## Experimente sem modificar um produto

```sh
python .agents/harness/harness.py context --task "corrigir erro de autorização" --phase implementation
python .agents/harness/harness.py context --feature MYSDD-004 --requirement REQ-CTX-001 --kind new_feature --phase planning --emit
python .agents/harness/harness.py index --check
python scripts/context_benchmark.py
```

O primeiro comando mostra o manifesto. O segundo devolve também os documentos. O orçamento padrão é de 16 mil tokens estimados. Acima do limite, reduza o escopo mantendo os controles obrigatórios.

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

### Instalação por tecnologia

Na raiz do framework, para adicionar componentes a uma instalação existente, use o comando abaixo.

```sh
python scripts/my_sdd.py update ../meu-projeto --backend --stack node-express --stack postgresql --stack redis
```

Os [seis packs de tecnologia](packs/stacks/README.md) são opcionais. A atualização mantém os packs anteriores. Antes de migrar, revise conflitos e faça um commit ou backup. O instalador preserva Specs do produto e administra seus índices gerados. Mantenha `.agents/.harness-state/` e `.agents/.my-sdd-backups/` fora do Git.

## Como uma entrega avança

```mermaid
stateDiagram-v2
    [*] --> not_started
    not_started --> in_progress: iniciar com escopo e aprovação quando exigida
    in_progress --> implemented: código e testes disponíveis
    implemented --> verified: aceite e verificações passaram
    implemented --> in_progress: revisar escopo
    in_progress --> blocked: impedimento registrado
    blocked --> in_progress: retomada
    verified --> in_progress: reabrir
```

O diagrama mostra o caminho principal. Há também adiamento e cancelamento nas [transições permitidas](.agents/harness/WORKFLOWS.yaml). Se um teste falhar, o estado fica em `implemented`. O agente corrige o problema e repete a verificação. Os recibos históricos são auditáveis. A CI testa a versão de código em uso.

## Segurança durante a entrega

A Skill [security](.agents/skills/security/SKILL.md) reúne 15 referências. O risco é cumulativo. O tipo explícito de tarefa preserva controles identificados na descrição, na Spec do requisito e na configuração do produto. A classificação por termos pode errar. Registre controles obrigatórios em `security.requirements` e confira o manifesto antes da transição.

Para trabalho sensível, registre a aprovação real, configure testes do produto e forneça o relatório por requisito. Falta de controle, falha, exceção vencida ou ferramenta ausente impedem a conclusão. Consulte o [exemplo de relatório e integração com scanners](.agents/harness/README.md#revisao-de-seguranca). As permissões de Git e da CI continuam sob responsabilidade da equipe.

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

Na raiz do projeto, revise os comandos de teste em `.agents/specs/HARNESS.json`. Vincule um aceite específico a cada requisito. O exemplo pressupõe um requisito sem risco adicional. Substitua DEMO e REQ-001 pelos identificadores da tarefa liberada. O último comando executa programas do projeto, portanto revise-os antes de declarar confiança.

```sh
python .agents/harness/harness.py context --feature DEMO --requirement REQ-001 --kind new_feature --emit
python .agents/harness/harness.py transition DEMO REQ-001 in_progress --kind new_feature
# Escreva o teste que falha, implemente e valide.
python .agents/harness/harness.py transition DEMO REQ-001 implemented
python .agents/harness/harness.py verify DEMO REQ-001 --trust-project-tools
```

## Referência de comandos

Use Python 3.10 ou superior. Os [modos de entrevista](#como-escolher-o-nível-de-entrevista) são instruções para o agente. Os comandos `python` são executados no terminal.

| Quero… | Onde começar |
|---|---|
| Pedir uma entrevista ou ir direto à implementação | [Modos de entrevista](#como-escolher-o-nível-de-entrevista) |
| Instalar, consultar ou atualizar o framework | [Instalador](#instalador) |
| Escolher tarefa e consultar impedimentos | [Planejamento e sprints](#planejamento-e-sprints) |
| Carregar uma parte das Specs ou uma Skill | [Contexto e opções](#contexto-e-opções) |
| Avaliar uma mudança de regra | [Regras e índices](#regras-e-índices) |
| Iniciar, bloquear, retomar ou concluir trabalho | [Estados do requisito](#estados-do-requisito) |
| Executar testes e conferir evidências | [Verificação e auditoria](#verificação-e-auditoria) |
| Validar o próprio my-SDD | [Manutenção do framework](#manutenção-do-framework) |

**Onde executar.** Use a raiz do clone do my-SDD para instalação e manutenção. Para os demais comandos, entre na raiz do projeto instalado. Os exemplos com `MYSDD-005` e `BR-SDD-001` usam dados do próprio framework. Nos exemplos com `DEMO` e `REQ-001`, substitua os dois IDs pelos do seu projeto.

### Como conduzir a conversa

Só `/direct`, `/clarify` e `/grill-me` são prefixos reconhecidos pelo seletor. Para voltar à escolha automática, omita o prefixo e use `--mode auto` no terminal. Durante uma entrevista, você também pode dar instruções em linguagem natural. Elas dependem do agente e do contexto disponível.

| Pedido no chat | Intenção |
|---|---|
| Aprofundar | Explorar consequências, alternativas e casos extremos da decisão atual. |
| Pular | Registrar a dúvida como pendente e seguir para outra questão independente. |
| Pausar | Resumir decisões tomadas e perguntas abertas para continuar depois. |
| Retomar | Usar o resumo ou a Spec salva para continuar da primeira pendência. |
| Só pesquisa | Investigar e apresentar achados sem editar o projeto. |
| Redigir agora | Consolidar a Spec com as decisões disponíveis e destacar lacunas. |
| Modo direto | Pedir execução com premissas seguras. Para selecionar o modo pelo Harness, use `/direct` no início da tarefa. |

Pausar a conversa não muda o estado de um requisito. Para registrar um bloqueio no projeto, use `transition` com motivo.

### Instalador

| Comando na raiz do my-SDD | Efeito |
|---|---|
| `python scripts/my_sdd.py init ../meu-projeto --planning` | Inicializa o destino e habilita planejamento. |
| `python scripts/my_sdd.py status ../meu-projeto` | Mostra a instalação registrada em `.my-sdd.json` e a quantidade de features. |
| `python scripts/my_sdd.py update ../meu-projeto` | Atualiza os arquivos gerenciados e mantém os pacotes anteriores. Requer uma instalação existente. |

Em `init` e `update`, combine as opções necessárias.

| Opção | O que inclui ou altera |
|---|---|
| `--backend`, `--frontend`, `--llm-native` | Pacotes de competências por área. Cada opção é independente. |
| `--planning` | Scripts de planejamento e modelos iniciais ausentes. Um roadmap manual precisa ser preservado antes de ativar o pacote. |
| `--stack NOME` | Repita para combinar `node-express`, `postgresql`, `redis`, `supabase`, `wasp` e `python-fastapi`. |
| `--force` | Após revisar conflitos, permite substituir arquivos gerenciados modificados. O instalador guarda cópias em `.agents/.my-sdd-backups/`. Confira e reaplique personalizações locais. |

### Planejamento e sprints

Disponível com `--planning`. Para saber o que implementar, comece por `next`. Se não houver tarefa liberada, confira a sprint e os bloqueios.

| Comando | Resultado |
|---|---|
| `python scripts/project.py status` | Resumo do progresso. |
| `python scripts/project.py sprint` ou `python scripts/project.py sprint current` | Progresso e requisitos da sprint atual. |
| `python scripts/project.py sprint S01` | Consulta uma sprint pelo ID. |
| `python scripts/project.py next` | Sugere a próxima tarefa liberada, sem iniciá-la. |
| `python scripts/project.py blockers` | Lista motivos registrados e dependências pendentes. |
| `python scripts/project.py update` ou `python scripts/update_roadmap.py` | Regenera `ROADMAP.md` a partir do plano e dos estados. |
| `python scripts/project.py audit` | Confere vínculos e detecta um painel desatualizado, sem reescrevê-lo. |

### Contexto e opções

O Harness oferece `context`, `index`, `rules`, `transition`, `verify`, `tool` e `audit`. Use `--help` após o subcomando para consultar a sintaxe. A opção global `--root` vem **antes** do subcomando.

```sh
python .agents/harness/harness.py --help
python .agents/harness/harness.py context --help
python .agents/harness/harness.py --root . context --kind documentation
python .agents/harness/harness.py context --feature MYSDD-005 --requirement REQ-RULE-001 --phase verification --emit
python .agents/harness/harness.py context --kind bugfix --skill verification --reference verification:references/VERIFICATION_MATRIX.md --emit
```

**Opções de `context` e `transition`.** Ao iniciar o trabalho, repita a descrição, o modo e os controles usados na seleção. Cada chamada calcula seu próprio contexto.

| Opção | Como usar |
|---|---|
| `--task "texto"` | Descreve a tarefa para classificar tipo e risco. Aceita os três prefixos no início do texto. O manifesto omite a descrição. |
| `--kind TIPO` | Seleciona a rota. Um tipo explícito preserva os controles de risco aplicáveis. |
| `--mode auto` | Usa a seleção automática padrão. No chat, basta omitir o prefixo. |
| `--mode direct`, `--mode clarify`, `--mode grill-me` | Escolhe o modo explicitamente, com prioridade sobre o prefixo. |
| `--uncertainty none`, `focused` ou `broad` | Informa a avaliação do agente após a leitura. Em modo automático sem prefixo, seleciona respectivamente `direct`, `clarify` ou `grill-me`. |
| `--control authorization` | Acrescenta um [controle reconhecido](.agents/harness/risk.py). Pode ser repetido. |
| `--skill testing` | Inclui uma competência instalada por nome. Pode ser repetido. |
| `--spec PRODUCT.md` | Inclui um documento existente relativo a `.agents/specs/`. Repita para outros arquivos. Pedir `BUSINESS_RULES.md` explicitamente traz o catálogo inteiro. |
| `--reference verification:references/VERIFICATION_MATRIX.md` | Inclui um arquivo de `references/` ou `assets/` de uma Skill selecionada. Pode ser repetido. |

As [rotas padrão](.agents/harness/CONTEXT.yaml) do núcleo são `general`, `new_feature`, `bugfix`, `refactoring`, `documentation` e `security_change`. Com `--llm-native`, há também `llm_native`, `rag`, `tool_integration`, `memory`, `multimodal`, `adaptive` e `ai_observability`. Consulte `context.routing` em `HARNESS.json` para rotas adicionais do produto.

Os valores aceitos por `--control` são `authentication`, `authorization`, `session-management`, `data-protection`, `database-security`, `input-validation`, `api-security`, `file-upload`, `rate-limiting`, `supply-chain`, `security-headers`, `logging-monitoring`, `payment-security`, `deployment-security` e `threat-modeling`. O Harness acrescenta os controles dependentes.

**Opções exclusivas de `context`**

| Opção | Resultado |
|---|---|
| `--feature ID` e `--requirement ID` | Selecionam a feature e, dentro dela, o requisito com suas regras vinculadas. Informe a feature ao filtrar por requisito. |
| `--phase FASE` | `discovery` localiza o escopo, `requirements` refina o aceite, `planning` orienta o plano, `implementation` apoia a execução, `verification` reúne evidências e `full` é a seleção padrão. |
| `--budget 8000` | Limita a estimativa em tokens. Se exceder o limite, reduza o escopo. O orçamento deve ser positivo e respeitar o máximo do projeto. |
| `--known HASH` | Reutiliza o SHA-256 de um documento ainda presente no contexto. Copie o valor de `manifest.documents[].sha256` e repita a opção para outros documentos. |
| `--emit` | Inclui o texto dos documentos selecionados. Sem essa opção, consulte os metadados e o modo em `manifest.discovery_mode`. |

### Regras e índices

Na raiz do my-SDD, estes comandos consultam uma regra real. Em outro projeto, troque o ID por uma regra do seu catálogo.

```sh
python .agents/harness/harness.py rules validate
python .agents/harness/harness.py rules impact --rule BR-SDD-001
python .agents/harness/harness.py rules coverage
python .agents/harness/harness.py rules stale
```

| Ação | Quando usar |
|---|---|
| `rules validate` | Detectar IDs duplicados, metadados inválidos e vínculos com regras ausentes ou em rascunho. |
| `rules impact --rule ID` | Antes da edição, listar requisitos afetados e obter o hash da regra. |
| `rules coverage` | Ver requisitos sem vínculo e regras sem recibo atual. A métrica mede rastreabilidade, não cobertura de linhas. |
| `rules stale` | Após a edição, detectar evidência desatualizada nos requisitos verificados. Retorna código 1 se houver pendências. |

| Comando | Arquivo ou catálogo afetado |
|---|---|
| `python .agents/skills/spec-lifecycle/scripts/spec_status.py .` | Recria `.agents/specs/INDEX.md` a partir dos estados. O ponto indica a raiz do projeto. |
| `python .agents/harness/harness.py index` | Atualiza os índices e registros de Skills e Specs. |
| `python .agents/harness/harness.py index --check` | Detecta divergências nos catálogos sem regenerá-los. Útil na CI. |

### Estados do requisito

Use `python .agents/harness/harness.py transition DEMO REQ-001 ESTADO`. Os IDs são posicionais. Escolha **uma** ação conforme o estado atual e as [transições permitidas](.agents/harness/WORKFLOWS.yaml).

| Substitua `ESTADO` por | Efeito |
|---|---|
| `in_progress --kind new_feature --mode clarify` | Inicia, retoma ou reabre o requisito e seleciona o contexto. Ao reabrir, o histórico continua em disco. |
| `implemented` | Registra a implementação pronta para verificação. |
| `blocked --reason "Dependência externa indisponível"` | Registra um impedimento. |
| `deferred --reason "Transferido para a próxima sprint"` | Adia o trabalho. |
| `cancelled --reason "Escopo retirado"` | Cancela o requisito. No fluxo padrão, o cancelamento é terminal. |

Os três últimos estados exigem `--reason`. Evite dados sensíveis no motivo. Em trabalho de risco, acrescente `--approved` ao iniciar somente após aprovação humana. A opção registra uma declaração. O estado `verified` é atribuído pelo comando `verify` após sucesso.

### Verificação e auditoria

Antes de executar programas, revise `tools` e `acceptance` em `.agents/specs/HARNESS.json`. Os exemplos são alternativas. O nome `unit` depende do registro local.

| Comando | Quando usar |
|---|---|
| `python .agents/skills/security/scripts/validate_security_report.py DEMO REQ-001` | Conferir o relatório de segurança de um requisito iniciado. Os testes são executados pelo Harness separadamente. |
| `python .agents/harness/harness.py tool unit --trust-project-tools` | Executar uma ferramenta registrada isoladamente. Para ferramentas com escrita ou efeito externo, também é obrigatório declarar a aprovação com `--approved`. |
| `python .agents/harness/harness.py verify DEMO REQ-001 --trust-project-tools` | Executar verificações e aceite de um requisito implementado. Para regras vinculadas, preencha o [relatório](.agents/skills/verification/assets/VERIFICATION_REPORT.md). |
| `python .agents/harness/harness.py verify DEMO REQ-001 --recheck --trust-project-tools` | Repetir os testes de um requisito verificado com recibo válido e regras inalteradas. Se as regras mudaram, reabra o requisito. |
| `python .agents/harness/harness.py audit` | Conferir evidências dos requisitos verificados. |
| `python .agents/harness/harness.py audit --strict` | Rejeitar evidências legadas sem recibo do Harness. |
| `python .agents/harness/harness.py audit --strict --fresh` | Exigir também que todos os recibos avaliados correspondam às fontes atuais. Uma mudança posterior pode invalidar essa comparação mesmo quando o histórico é íntegro. |

O CLI do Harness retorna `0` em caso de sucesso, `1` para verificações reprovadas ou ferramentas sem sucesso e `2` para argumentos inválidos ou erros tratados de configuração e execução. As auditorias consultam evidências. Para produzir novas evidências, execute `verify`.

### Manutenção do framework

Execute no clone do my-SDD. O último comando mede o contexto selecionado para tarefas de referência.

```sh
python scripts/validate_repo.py
python -m unittest discover -s tests -v
python scripts/mutation_check.py
python scripts/context_benchmark.py
```

Para detalhes, consulte o [guia de engenharia](docs/GUIA.md), o [Harness](.agents/harness/README.md) e o [catálogo de competências](docs/SKILL-CATALOG.md).
