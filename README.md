# my-SDD 1.3.2

O my-SDD ajuda um agente a transformar uma ideia em uma entrega verificável. A equipe define o problema, registra regras, desenha a experiência quando necessário e especifica o comportamento antes da implementação. O Harness seleciona o contexto, verifica a prontidão, executa os testes configurados e registra evidências.

[Índice local](#índice-local-de-código) · [Ponytail](#ponytail-e-reuso-de-métodos) · [Métricas](#contexto-incremental-e-métricas) · [Perfis](#perfis-de-projeto) · [Começar um projeto](#primeiro-projeto) · [Arquitetura](#arquitetura-do-produto-à-entrega) · [Comandos de conversa](#comandos-de-etapa) · [Prontidão](#prontidão-e-impacto) · [Referência completa](#referência-de-comandos) · [Migrar](#migração-da-versão-08)

## Primeiro projeto

Na raiz do clone do my-SDD, instale o núcleo e os pacotes que o produto precisa. O núcleo usa Python 3.10+ e a biblioteca padrão. Este exemplo cria um projeto web com planejamento.

```sh
python scripts/my_sdd.py init ../meu-produto --frontend --planning
cd ../meu-produto
python .agents/harness/harness.py start --ui
python .agents/harness/harness.py resume
```

Abra a pasta criada no editor e peça ao agente que leia o AGENTS.md. Um primeiro pedido possível é `/start-project /grill-me Quero ajudar pequenos comerciantes a conferir pedidos duplicados. Comece pelas evidências do problema e pelo limite de investimento.`

O primeiro diagnóstico deve indicar pendências. Os arquivos contêm rascunhos. Para uma API, biblioteca ou pipeline sem telas, omita `--frontend` e use `start` sem `--ui`. O planejamento é opcional. O instalador prepara as competências e o comando `start` cria os documentos ausentes. Nenhum deles chama um modelo de IA.

## Perfis de projeto

Escolha o perfil na instalação. Para uma API sem telas, execute estes comandos a partir do clone do framework.

```sh
python scripts/my_sdd.py init ../pedidos --profile backend --stack node-express --stack postgresql
cd ../pedidos
python .agents/harness/harness.py start
python .agents/harness/harness.py context --task "Implementar API de pedidos" --phase implementation --emit
```

| Perfil | O que acrescenta ao núcleo | Exemplo de tarefa |
|---|---|---|
| `minimal` | Contrato compacto e 14 competências centrais | Especificar uma biblioteca |
| `backend` | Serviços, contratos de API, persistência e observabilidade | Implementar endpoint de pedidos |
| `frontend` | Interface, acessibilidade e Design Engineering | Implementar tela de consulta |
| `fullstack` | Pacotes backend e frontend | Implementar endpoint e tela |
| `data` | `data-engineering` para ingestão, qualidade e reprocessamento | Implementar ETL da CVM |
| `ai` | Pacote LLM Native com RAG, agentes e avaliação | Implementar recuperação com RAG |
| `automation` | `workflow-automation` para eventos, repetição segura e retomada | Implementar workflow n8n |

```mermaid
flowchart TD
  A["init ou update"] --> B{"Perfil salvo ou solicitado?"}
  B -->|Sim| C["Gerar AGENTS.md compacto e instalar pacotes"]
  B -->|Não| D["Manter contrato tradicional"]
  C --> E["Selecionar por tarefa, fase e pacotes"]
  D --> F["Selecionar por tipo e fase"]
  E --> G["Incluir controles e competências explícitas"]
  F --> G
  G --> H["Conferir orçamento e emitir manifesto"]
```

O perfil define quais competências ficam disponíveis. O Harness usa palavras da tarefa em português e inglês nas fases `planning`, `implementation` e `full`. Por exemplo, “endpoint” seleciona `backend-development`, e “OpenAPI” seleciona `api-design`. A seleção adicional respeita o estágio de conversa e fica fora da descoberta e do tipo `documentation`. Confira `manifest.skills` e use `--skill` para completar uma seleção ambígua. As opções `--stack` continuam independentes. Para criar jornadas e protótipos, instale um perfil com frontend e use `start --ui`.

Na raiz do framework, combine perfis ou amplie um projeto existente.

```sh
python scripts/my_sdd.py init ../assistente --profile backend --profile ai
python scripts/my_sdd.py init ../coletor --profile data --profile automation --planning
python scripts/my_sdd.py update ../pedidos --profile backend
python scripts/my_sdd.py status ../pedidos
```

O arquivo `.my-sdd.json` registra perfis, pacotes e hashes. O comando `update` preserva Specs e soma pacotes. Se um projeto já possui frontend, adicionar backend mantém ambos. O perfil `minimal` aceita planejamento, exige ausência de pacotes técnicos e pode evoluir para um perfil especializado. Sem perfil salvo ou solicitado, as opções tradicionais mantêm o contrato genérico. Revise conflitos locais antes de usar `--force`, que cria uma cópia de segurança.

**Medição reproduzível.** Para comparar, repita o primeiro exemplo em outra pasta trocando `--profile backend` por `--backend` e acrescentando `--skill backend-development` ao comando `context`. Em instalações limpas, o contexto estimado passou de 6.286 para 4.043 tokens (35,7% a menos). Ambos selecionaram `testing`, `backend-development`, `security` e os controles de API, autorização e validação de entradas. O perfil dispensa instruções de interface nessa tarefa. O custo real depende do modelo, do editor e dos documentos do projeto. A estimativa mede apenas o contexto selecionado pelo Harness.

## Arquitetura do produto à entrega

```mermaid
flowchart TD
    A["Ideia ou mudança"] --> B["Product Discovery · PRODUCT.md"]
    B --> C["Regras de negócio · BUSINESS_RULES.md"]
    C --> D{"Há interação visual?"}
    D -->|Sim| E["Design Engineering · jornadas e protótipo"]
    E -->|Regra descoberta| C
    D -->|Não| F["Arquitetura, decisões e contratos"]
    E -->|Jornada revisada| F
    F --> G["SPEC.md · critérios e vínculos"]
    G --> H["PLAN.md e TASKS.md"]
    H --> I{"Prontidão do requisito"}
    I -->|Pendências| G
    I -->|Pronto| J["TDD e implementação"]
    J --> K{"Verificação e aceite"}
    K -->|Falha| J
    K -->|Sucesso| L["Recibo, estado e entrega"]
    L --> M["Métricas observadas e feedback"]
    M -->|Reavaliar hipótese| B
```

Uma equipe pode voltar à etapa que originou a dúvida. Um protótipo pode revelar um limite ausente. Um experimento pode justificar encerrar a ideia antes de escrever código. Em correções com resultado já conhecido, consulte os artefatos afetados e siga direto para o teste de regressão.

### Decisões de cada etapa

| Etapa | Pergunta e entrega | Critério para avançar |
|---|---|---|
| [Product Discovery](.agents/skills/product-discovery/SKILL.md) | Quem enfrenta o problema, que alternativa usa e quanto vale investir? Registre público, comprador, papéis, hipótese, MVP, exclusões, prazo e custo. | Objetivo observável, fonte, teste da hipótese e decisão registrada. |
| [Regras](.agents/skills/business-rules/SKILL.md) | Quais limites, exceções, permissões, cálculos e transições governam o comportamento? Use a [tabela de decisão](.agents/skills/business-rules/assets/DECISION_TABLE.template.md). | IDs estáveis, exemplos de fronteira e regras aprovadas. |
| [Design Engineering](packs/frontend/skills/design-engineering/SKILL.md) | Como o usuário entra, escolhe, conclui e se recupera de um erro? | Jornada revisada, estados de tela e referência ao protótipo ou dispensa justificada. |
| Arquitetura e SDD | Quais limites, contratos, decisões técnicas, dependências e testes sustentam a entrega? | SPEC vinculada, plano, tarefas, estado inicial e comandos de aceite. |
| Implementação e verificação | Qual comportamento foi demonstrado? | Testes, uso real, observações e recibo do Harness. |
| Feedback | Qual foi o efeito depois da entrega? | Compare coorte, janela e resultado com a meta. Registre a fonte e decida se continua, ajusta ou encerra. |

### Comandos de etapa

Use **uma etapa** e, opcionalmente, **um modo de entrevista** no início da mensagem, em qualquer ordem. No terminal passe a mensagem inteira em `context --task`. A resposta inclui `manifest.stage`, `manifest.discovery_mode` e as Skills. A escolha de uma etapa pelo seletor não executa ferramentas nem altera os estados de entrega.

| Pedido no chat | Ação esperada do agente |
|---|---|
| `/start-project /grill-me Quero criar um produto de conciliação.` | Identificar o tipo de projeto, iniciar documentos ausentes e entrevistar antes de implementar. |
| `/product-discovery /clarify Revise o MVP e a hipótese de preço.` | Refinar problema, evidências, alternativas, métrica, limite de investimento e exclusões. |
| `/business-rules Modele duplicidades e cancelamentos.` | Consolidar invariantes, exceções e exemplos por ID. |
| `/design-engineering Desenhe a jornada de importação.` | Definir navegação, estados, componentes, responsividade e acessibilidade. Requer frontend. |
| `/prototype Crie uma prévia navegável com dados fictícios.` | Adaptar o HTML local e revisar a interação antes da implementação. Requer frontend. |
| `/spec Especifique a conferência do lote.` | Redigir a SPEC com vínculos e critérios de aceite. |
| `/plan Planeje a entrega em tarefas testáveis.` | Planejar arquitetura, riscos, sequência, testes e reversão. |
| `/verify Confira o requisito e liste o que ficou sem teste.` | Exercitar o comportamento, executar verificações autorizadas e relatar evidências. |
| `/resume Retome a primeira decisão pendente.` | Consultar arquivos e estados, apontar impedimentos e escolher o próximo passo. |

```sh
python .agents/harness/harness.py context --task "/start-project /grill-me Criar um produto" --emit
python .agents/harness/harness.py context --task "/clarify /business-rules Conferir duplicidade"
python .agents/harness/harness.py context --task "/design-engineering Desenhar jornada" --phase discovery --emit
```

### Prontidão e impacto

Na raiz do projeto instalado, use os comandos abaixo. Substitua `F001`, `REQ-001` e os IDs de exemplo pelos valores do produto.

| Comando | Resultado |
|---|---|
| `python .agents/harness/harness.py start` | Cria produto, regras, métricas e política de prontidão ausentes. Preserva arquivos existentes e atualiza os índices. |
| `python .agents/harness/harness.py start --ui` | Acrescenta a estrutura visual opcional do pacote frontend. |
| `python .agents/harness/harness.py start --enforce` | Ativa controles obrigatórios. Pode ser combinado com `--ui`. Execuções posteriores sem a opção mantêm a política. |
| `python .agents/harness/harness.py readiness` | Diagnóstico geral, equivalente a `readiness all`. |
| `python .agents/harness/harness.py readiness product` | Confere campos de produto, objetivos, aprovação declarada e bloqueios. |
| `python .agents/harness/harness.py readiness rules` | Confere regras aprovadas, exemplos, exceções e vínculos a regras ausentes ou em rascunho. |
| `python .agents/harness/harness.py readiness ux` | Verifica experiência e jornadas. Retorna `SKIPPED` para projetos sem UI. |
| `python .agents/harness/harness.py readiness spec --feature F001 --requirement REQ-001` | Verifica a etapa da SPEC, incluindo aceite registrado, vínculos, testes planejados e dependências. |
| `python .agents/harness/harness.py readiness --feature F001 --requirement REQ-001` | Executa as quatro etapas no escopo selecionado. Uma jornada em rascunho de outro requisito não bloqueia esta avaliação. |
| `python .agents/harness/harness.py impact OBJ-001` | Lista jornadas e requisitos afetados pelo objetivo. Aceita também `J-001` ou `BR-AREA-001`. |
| `python .agents/harness/harness.py resume` | Mostra pendências, requisitos abertos e próximo passo sugerido. Também aceita `--feature F001 --requirement REQ-001`. |

`readiness` retorna 0 quando pronto, 1 quando bloqueado e 2 para erro de entrada ou configuração. Leia `checks`, `blockers` e `next_stage`. Uma etapa isolada avalia só seus critérios. Use o diagnóstico completo antes de executar. `resume` é uma consulta, mesmo com bloqueios. Use `project.py next` para a prioridade da sprint.

A política fica em `.agents/specs/READINESS.json`. Os dois campos são booleanos. Por padrão `{"ui": false, "enforce": false}`. Com `enforce` ativo, o Harness confere a prontidão ao iniciar ou retomar, ao marcar `implemented` e ao executar `verify`, inclusive com `--recheck`. O registro de impedimento continua disponível. Para mudar uma política existente, revise o arquivo no projeto e registre a decisão no Git.

### Como preencher os documentos

Use os nomes dos campos dos modelos em inglês e redija os valores no idioma do produto. Mantenha cada campo em uma linha, uma vez por seção. Remova marcadores de exemplo. Os arquivos ficam em `.agents/specs/`.

1. No [modelo de produto](.agents/skills/product-discovery/assets/PRODUCT.template.md), use um título de nível 2 por objetivo, como `## OBJ-001`. Marque afirmações como `FACT` com fonte, `HYPOTHESIS`, `ASSUMPTION`, `DECISION`, `CONSTRAINT` ou `OPEN_QUESTION`. Registre a linha de base como `unknown` se precisar medi-la. Declare `Approval: approved by Nome` somente após revisão real. Use `Blockers: none` quando não houver pendências impeditivas.
2. No [catálogo de regras](.agents/skills/spec-lifecycle/assets/BUSINESS_RULES.template.md), registre `Revision`, `Status`, `Risk`, comportamento, `Exceptions` e `Examples`. Conserve propostas em `draft`. Para um produto sem regras aplicáveis, registre `No-Rules: motivo` no cabeçalho do produto. Use o mesmo campo na SPEC ou jornada dispensada em lugar de `Business-Rules`.
3. Em projetos visuais, preencha `ux/UX.md` e [uma jornada](packs/frontend/skills/design-engineering/assets/JOURNEY.template.md) por arquivo, como `ux/journeys/J-001.md`. Use `Review: approved by Nome` após revisão. Informe o caminho relativo em `Prototype` ou `Prototype: skip motivo` se dispensado.
4. Em `features/F001/`, preencha os [modelos de SPEC, PLAN, TASKS e STATE](.agents/skills/spec-lifecycle/assets/). Integre o [bloco de prontidão](.agents/skills/spec-lifecycle/assets/READY.template.md) em cada seção de requisito. Associe tarefas ao estado inicial e configure os testes específicos em `HARNESS.json`. Com planejamento, atualize também os vínculos em `REQUIREMENTS.md` e `roadmap.json`.
5. Após entregar, registre em `METRICS.md` a data, versão, objetivo, resultado, fonte e próxima decisão. O agente deve consultar medições reais. O Harness não coleta dados de uso.

Exemplo de trecho de SPEC para uma importação. A jornada deve apontar para o mesmo objetivo e suas regras devem estar incluídas na seção. Separe múltiplos IDs de regras, jornadas e dependências por espaços. Em `Requires`, use `none` ou referências como `F002/REQ-004` já verificadas. Em um projeto visual, um requisito sem interface pode usar `No-UI: motivo` em vez de `Journey`.

```markdown
## REQ-001
Objective: OBJ-001
Business-Rules: BR-IMPORT-001
Journey: J-001
Scope: Conferir o lote antes de gravar.
Exclusions: Sincronização automática.
Acceptance: Repetir o mesmo lote mantém o saldo e o total de registros.
Requires: none
Contracts: POST /imports com chave de idempotência.
Tests: Repetição, interrupção e arquivo inválido.
Risks: Validar origem e limitar o tamanho do arquivo.
Blockers: none
```

```mermaid
flowchart TD
    O["OBJ-001 · reduzir retrabalho"] --> J["J-001 · conferir lote"]
    O --> R["REQ-001 · importar"]
    B["BR-IMPORT-001 · idempotência"] --> J
    B --> R
    J --> R
    R --> T["Teste de reimportação"]
    T --> E["Relatório e recibo"]
    E --> M["Métrica observada"]
    M --> O
```

O diagnóstico identifica inconsistências estruturais e referências inválidas. A equipe ainda precisa avaliar se a hipótese é verdadeira, se as regras são coerentes, se o teste é suficiente e se a interface é utilizável. As aprovações são declarações locais, sem autenticação de identidade.

### Protótipo e revisão visual

O pacote frontend inclui uma [prévia de importação](packs/frontend/skills/design-engineering/assets/prototype.html) com erro, recuperação e confirmação. Abra `.agents/specs/ux/prototypes/index.html` localmente após `start --ui`. Adapte a tela à jornada com dados fictícios. Revise teclado, foco, leitura de mensagens, contraste, zoom, movimento e responsividade, com WCAG 2.2 AA como meta.

O script opcional abaixo usa Playwright e Chromium. Execute em ambiente de testes com HTML confiável. Pode-se apontar `CHROMIUM_PATH` para um navegador já instalado.

```sh
python -m pip install playwright
python -m playwright install chromium
python .agents/skills/design-engineering/scripts/visual_check.py .agents/specs/ux/prototypes/index.html
```

As capturas de 360, 768 e 1440 px ficam em `.agents/.harness-state/visual/index/`. O script verifica largura, título, região principal, atributos alternativos e erros de página. Após revisão, copie as imagens aprovadas para uma pasta separada. Para comparar, repita o comando com `--baseline caminho/da/pasta`. A comparação binária exige navegador, fontes e ambiente equivalentes. Não certifica acessibilidade.

Use `ux/ASSETS.md` para relacionar frames e versões do Figma aos componentes, variáveis e tokens CSS. Registre o briefing, a origem, os direitos, a revisão e o destino de cada imagem. Para importar variáveis, informe o frame e a versão ao agente com o conector Figma disponível ou forneça a exportação. O agente normaliza os valores em [ux/visual.json](packs/frontend/skills/design-engineering/assets/visual.template.json). Os tokens devem ser cores hexadecimais de 6 ou 8 dígitos ou medidas numéricas sem unidade, em px, rem, em ou %. Confira a prévia antes de integrar o CSS.

```sh
python .agents/skills/design-engineering/scripts/visual_assets.py tokens .agents/specs/ux/visual.json
python .agents/skills/design-engineering/scripts/visual_assets.py queue .agents/specs/ux/visual.json
```

O primeiro comando imprime CSS. O segundo prepara uma fila JSON e recusa IDs duplicados, campos incompletos ou pedidos sem aprovação. A recusa do exemplo inicial é intencional. Preencha cada briefing, indique origem e direitos e confirme a autorização antes de marcar `approved`. Quando solicitado, o agente usa a ferramenta de imagens disponível para criar uma amostra e aguarda revisão antes do lote. Sem conector, o fluxo permanece local. Nenhum dos scripts envia dados externos. Os tokens do protótipo são exemplos. A aplicação mantém sua fonte canônica.

### Migração da versão 0.8

No clone atualizado, rode `python scripts/my_sdd.py update ../meu-produto`. Acrescente `--frontend` se precisar das jornadas. Confira conflitos antes de substituir arquivos. Um projeto legado permanece sem bloqueio adicional até a adesão explícita.

Na raiz do produto, execute `start` ou `start --ui`, confira os arquivos preservados e adapte os campos gradualmente. O formato de produto passou a usar objetivos com ID. Títulos antigos de nível 2 precisam ser ajustados antes de ativar a política. Consulte `readiness` por requisito, resolva pendências e só então use `start --enforce`. Revalide recibos quando a árvore mudar. O marco 0.9 de descoberta e design está incluído na entrega 1.0, sem instalação intermediária.


## Responsabilidade de cada documento

| Documento | Responsabilidade |
|---|---|
| AGENTS.md | Orienta o agente, define prioridades e limites de atuação. |
| READINESS.json | Controla a inclusão da etapa visual e o bloqueio por prontidão. |
| METRICS.md | Registra resultados e decisões após a entrega. |
| ux/UX.md, ux/journeys/ e ux/ASSETS.md | Organizam a interação, jornadas e recursos visuais opcionais. |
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

## Arquitetura do Harness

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

## Índice local de código

O comando `code-index` atualiza o índice SQLite antes de cada consulta. Sem argumento, apenas atualiza e mostra estatísticas. O comando `index` continua gerando os catálogos de Skills e Specs. Nenhum deles chama um modelo de IA.

```mermaid
flowchart TD
    A["Consulta ou atualização"] --> B["Conferir arquivos e hashes"]
    B --> C{"Arquivo mudou?"}
    C -->|Sim| D["Extrair símbolos com AST ou Tree-sitter"]
    C -->|Não| E["Reutilizar metadados"]
    D --> F["SQLite local"]
    E --> F
    F --> G["Chamadas, testes, reuso e requisitos"]
    G --> H{"Definição única e curta?"}
    H -->|Sim| I["context --symbol"]
    H -->|Não| J["Revisar e escolher --source"]
```

Python usa a biblioteca padrão. Para analisar JavaScript, JSX, TypeScript e TSX, instale uma vez os pacotes opcionais no mesmo ambiente Python do Harness. As versões abaixo foram testadas com Python 3.12.

```sh
python -m pip install -r .agents/harness/requirements-code-index.txt
```

Na raiz do seu projeto, substitua `Price.calc` pelo nome de uma classe, função ou método existente. Consulte o manifesto antes de emitir código. Revise os trechos para evitar expor segredos.

```sh
python .agents/harness/harness.py code-index
python .agents/harness/harness.py code-index Price.calc --limit 5
python .agents/harness/harness.py context --symbol Price.calc --phase implementation
python .agents/harness/harness.py context --symbol Price.calc --phase implementation --emit
```

- **Impacto direto.** `calls` mostra nomes chamados. `callers` e `tests` listam candidatos que chamam o mesmo nome em fontes e arquivos de teste. Consulte outro símbolo para aprofundar. Em Python, o índice mantém o módulo das importações explícitas, inclusive com `as`, e a classe de `self` e `cls`. Assim, `unicodedata.normalize()` deixa de indicar recursão na função local `normalize`. A primeira consulta após a atualização reprocessa o cache. A análise é estática e segue a ordem do arquivo. Importações condicionais ou tardias, nomes redefinidos, herança, pacotes homônimos, receptores desconhecidos e chamadas dinâmicas ainda exigem revisão. JavaScript e TypeScript compartilham nomes simples entre si. O índice separa suas chamadas das de Python. Confira o contrato e a implementação. O campo `ambiguous` indica homônimos. Uma chamada pode ser `candidate`, `ambiguous` ou `unresolved`.
- **Reuso.** `similar` encontra corpos iguais pela AST de Python ou pelos bytes do corpo em JS/TS. Compare propósito, parâmetros, efeitos e regras de domínio antes de reutilizar. Para linguagens sem analisador ou buscas por variantes de nome, use `reuse SYMBOL` e a busca textual.
- **Rastreabilidade.** Coloque um marcador como `# REQ-PRICE-001` ou `// REQ-PRICE-001` imediatamente acima da declaração. Rode `index` ao alterar Specs e estados. O campo `specs` relaciona IDs encontrados no registro de requisitos aos arquivos SPEC que citam o ID. Um marcador não comprova atendimento do requisito.
- **Referências do editor.** Se um cliente LSP já produziu a lista JSON `Location[]` de `textDocument/references`, use `code-index Price.calc --lsp-refs < referencias.json`. Forneça somente o resultado para aquele símbolo. O Harness aceita caminhos locais indexados, converte a linha para base 1 e não inicia servidores. As referências complementam o relatório da consulta atual.
- **Limites.** Até 3.000 arquivos de até 512.000 bytes, sem links simbólicos, diretórios ocultos, dependências ou artefatos comuns de build. Fontes não rastreadas podem entrar. A cada consulta o Harness relê os arquivos para conferir hashes, reanalisa os que mudaram e remove registros obsoletos. Veja `scanned`, `parsed`, `removed` e `skipped`. O limite por lista vai de 1 a 20, com padrão 5. Confira `truncated` e `scan_limited`. Para definições de mais de 200 linhas, o campo `source` aponta o primeiro trecho e `partial` é verdadeiro. Em caso de ambiguidade, análise incompleta ou trecho longo, escolha `--source caminho:início-fim` explicitamente.
- **Privacidade.** O cache descartável `.agents/.harness-state/code-index.sqlite` armazena nomes, caminhos, relações, linhas e hashes. Mantenha a pasta fora do controle de versão. Remova o banco com o Harness parado para reconstruí-lo. Atualize após editar com `code-index` ou na próxima consulta. As Skills e os limites de orçamento se aplicam normalmente ao `context`.

## Ponytail e reuso de métodos

O contrato exige procurar métodos existentes antes de criar outro. Use [Ponytail](.agents/skills/ponytail/SKILL.md) para aprofundar a revisão. A abordagem é inspirada no [projeto Ponytail](https://github.com/DietrichGebert/ponytail). No my-SDD cada pedido define seu nível. Coloque o comando primeiro, seguido da etapa e do modo de entrevista, se necessários.

| Pedido | Comportamento |
|---|---|
| `/ponytail lite Corrigir recálculo do saldo` | Aplicar a checagem curta do contrato. |
| `/ponytail /plan /direct Implementar API de pedidos` | Usar o modo completo. Investigar a solução atual, contratos, usos e alternativas antes de adicionar código. |
| `/ponytail full Refatorar cálculo de total` | Mesmo nível completo, indicado explicitamente. |
| `/ponytail ultra Revisar a importação` | Adicionalmente justificar cada nova abstração, método público e dependência. |
| `/ponytail off Corrigir consulta` | Desativar a análise adicional nesse pedido. A revisão de reuso e os controles do projeto continuam valendo. |

Nos níveis completos, o Harness acrescenta `architecture`, `software-design` e `testing` ao planejamento e à implementação sem retirar competências da rota. Segurança continua orientada pelos riscos. Preserve Clean Architecture, SOLID, DDD, portas, invariantes, TDD e testes dos consumidores existentes. A opção de conversa orienta o agente. A CLI seleciona instruções e evidências, sem executar a refatoração.

```mermaid
flowchart TD
    A["Método proposto"] --> B["Buscar por nome, regra e comportamento"]
    B --> C{"Contrato equivalente?"}
    C -->|Sim| D{"Mesmo domínio e direção de dependência válida?"}
    D -->|Sim| E["Reutilizar pelo contrato público"]
    D -->|Não| F["Preservar limites e justificar separação"]
    C -->|Não| G["Avaliar configuração e recursos nativos"]
    G --> H["Implementar o necessário com TDD"]
    E --> I["Testar consumidores e revisar o diff"]
    F --> I
    H --> I
    I --> J["VERIFY com evidência da decisão"]
```

Exemplo de revisão de uma regra de cálculo. Procure também sinônimos, referências à regra e testes. Um total bruto e um total líquido podem coincidir hoje e evoluir separadamente. Confira moeda, arredondamento, impostos, permissões, erros, efeitos colaterais e transações antes de compartilhar a implementação. No VERIFY, cite o método reaproveitado ou registre o motivo da separação e os testes dos consumidores. A decisão semântica cabe ao agente e ao revisor.

```sh
python .agents/harness/harness.py reuse calcularTotal
python .agents/harness/harness.py reuse calcular_total --same-body
python .agents/harness/harness.py context --task "/ponytail full Implementar API de pedidos" --phase implementation --source src/pedidos.py:10-25 --emit
```

Substitua caminho e linhas por resultados do seu projeto. `reuse` localiza identificadores ignorando caixa e sublinhados. Em Python informa os limites da definição. `--same-body` procura também corpos de funções Python com árvore sintática igual, inclusive sob outro nome. Não detecta toda equivalência lógica. Em outras linguagens a busca é textual. Revise os candidatos antes de extrair ou remover métodos.

O comando percorre até 3.000 arquivos elegíveis e devolve até 50 ocorrências. Consulte `truncated`, `scanned` e `skipped`. Pastas ocultas, dependências e várias saídas de build ficam fora. Arquivos não rastreados podem entrar. Só inclua código revisado e sem segredos. `--source` aceita até 12 trechos de 1 a 200 linhas inclusivas em arquivos de código de até 512.000 bytes, dentro do projeto e sem links simbólicos. A seleção é explícita para manter o controle do conteúdo enviado.

## Contexto incremental e métricas

Use um ID novo por conversa e agente. Informe `--session` somente se o conteúdo das respostas anteriores ainda estiver disponível no contexto. O Harness local não consegue detectar compactações do editor. Após troca de agente, perda de histórico ou entrega incompleta, troque o ID ou use `tokens reset` antes de continuar.

```sh
python .agents/harness/harness.py context --task "Implementar API de pedidos" --phase planning --session pedidos01 --emit
python .agents/harness/harness.py context --task "Implementar API de pedidos" --phase implementation --session pedidos01 --emit
python .agents/harness/harness.py context --task "Implementar API de pedidos" --phase verification --session pedidos01 --emit
python .agents/harness/harness.py tokens report --session pedidos01
python .agents/harness/harness.py tokens hotspots --session pedidos01
python .agents/harness/harness.py tokens benchmark --task "Implementar API de pedidos"
python .agents/harness/harness.py tokens reset --session pedidos01
```

Cada chamada recalcula a seleção e os hashes. A prévia sem `--emit` não marca documentos como entregues. O Harness reenvia conteúdo alterado e identifica o restante por `reused`. Sem `--session` não há reuso automático entre chamadas. `--known` continua disponível para hashes confirmados. O estado local em `.agents/.harness-state/` inclui hashes, IDs, caminhos nos manifestos e contagens. Evite dados sensíveis nesses identificadores. O reset limpa os hashes da sessão e mantém o histórico de métricas.

| Comando ou opção | Uso |
|---|---|
| `tokens report` | Soma as emissões efetivas. Filtre por `--session`, `--feature` ou `--requirement`. Inclua as correções para medir o custo por requisito. |
| `tokens hotspots` | Lista até 20 documentos por custo emitido com os mesmos filtros. Confira `missing_manifests` se o cache foi limpo. |
| `tokens benchmark` | Simula planejamento, implementação e verificação sem alimentar o relatório de emissões. Aceita `--task`, `--kind`, `--feature` e `--requirement` com a feature. |
| `context --whole-skills` | Inclui os dois roteiros de teste. Na implementação de uma funcionalidade ou correção, o padrão escolhe o respectivo roteiro. Em trabalho misto use esta opção. A política central permanece obrigatória. |
| `context --complexity` | `auto` considera tipo e risco. Metas disponíveis em tokens estimados incluem `text` 1.000, `small` 2.000, `refactor` 3.000, `endpoint` 4.000, `feature` 6.000, `architecture` 10.000 e `critical` 16.000. |

A meta é consultiva. Se `over_target` for verdadeiro, revise o escopo. O teto `--budget` continua obrigatório. Nenhum deles autoriza excluir requisitos ou controles para caber no orçamento.

**Exemplo reproduzível no perfil backend** com Node Express e PostgreSQL, sem feature associada, usando os comandos acima em uma sessão nova.

| Fase | Sem reutilização | Sessão contínua |
|---|---:|---:|
| Planejamento | 5.448 | 5.448 |
| Implementação | 4.043 | 780 |
| Verificação | 5.018 | 1.350 |
| Total estimado | 14.509 | 7.578 |

A redução de 47,8% mede documentos do Harness pelo estimador de bytes UTF-8 dividido por três com margem por arquivo. O valor exclui o restante do histórico, metadados da resposta, ferramentas externas e geração do modelo. Compare também aprovação dos testes, retrabalho e riscos.

## Economia de contexto

O seletor lê os metadados das Skills localmente. Só devolve os corpos dos documentos escolhidos quando recebe `--emit`. Uma tarefa de documentação, por exemplo, seleciona `documentation` e `verification`. As referências de banco de dados ficam fora da saída até serem necessárias.

<!-- benchmark-start -->
| Tarefa | Todas as Skills do núcleo | Seleção por tipo | Redução por tipo | Apenas fase de implementação |
|---|---:|---:|---:|---:|
| Correção de bug | 14203 | 6703 | 52,8% | 5274 |
| Nova funcionalidade | 14203 | 9653 | 32,0% | 4793 |
| Documentação | 14203 | 5656 | 60,2% | 4386 |
<!-- benchmark-end -->

Reproduza com `python scripts/context_benchmark.py` na raiz do framework. A base inclui o contrato, o índice de progresso e os 14 arquivos SKILL.md do núcleo. A mesma tarefa é comparada sem uma feature, sem riscos adicionais e sem reaproveitar hashes. A última coluna mede apenas uma fase. Somar chamadas de várias fases sem reaproveitamento pode aumentar o total.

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
| Iniciar ou retomar o produto, conferir vínculos e prontidão | [Prontidão e impacto](#prontidão-e-impacto) |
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

Combine um dos [comandos de etapa](#comandos-de-etapa) com `/direct`, `/clarify` ou `/grill-me`. Para voltar à escolha automática, omita o prefixo e use `--mode auto` no terminal. Durante uma entrevista, você também pode dar instruções em linguagem natural. Elas dependem do agente e do contexto disponível.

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
| `--profile NOME` | Seleciona um [perfil](#perfis-de-projeto) em `init` e `update`. Repita para combinar especialidades. |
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

O Harness oferece `start`, `readiness`, `impact`, `resume`, `context`, `index`, `rules`, `transition`, `verify`, `tool` e `audit`. Use `--help` após o subcomando para consultar a sintaxe. A opção global `--root` vem **antes** do subcomando.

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
| `--task "texto"` | Descreve a tarefa para classificar tipo e risco. Aceita os prefixos de etapa e modo no início do texto. O manifesto omite a descrição. |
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
| `--session ID`, `--whole-skills`, `--complexity TIPO` | [Contexto incremental e métricas](#contexto-incremental-e-métricas). |
| `--source ARQUIVO:INÍCIO-FIM` | Inclui [trechos selecionados após a busca](#ponytail-e-reuso-de-métodos). |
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
