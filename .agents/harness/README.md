# Development Harness

Execute na raiz do projeto com Python 3.10+. O comando `context` seleciona evidências para o agente. O comando `verify` executa os programas registrados pela equipe.

```mermaid
flowchart LR
    A["Tarefa + Spec + política"] --> B["Tipo e riscos independentes"]
    B --> C["Fase, dependências e referências"]
    C --> D{"Cabe no orçamento?"}
    D -->|Sim| E["Manifesto + conteúdo opcional"]
    D -->|Não| F["Rever escopo"]
    E --> G["Transição e verificações"]
    G --> H["Recibo e auditoria"]
```

## Contexto e índices

- `python .agents/harness/harness.py index` gera o mapa raiz de .agents, o catálogo Markdown das Skills e registros JSON. Um projeto sem Specs mantém o diretório vazio. O índice de progresso das features é gerado pelo spec_status.py nas transições. Use `index --check` em CI para detectar divergências nos catálogos. Caminhos de índices manuais conflitantes ficam protegidos no gerador de catálogos.
- Use metadados simples em uma linha no frontmatter de cada Skill. Informe `name`, `description` e opcionalmente `requires: security, testing`. A seleção lê os cabeçalhos atuais, resolve dependências e recusa ciclos ou referências inexistentes. O registro gerado facilita descoberta sem carregar os corpos.
- Escolha `--kind` para fixar o fluxo e `--task` para sugerir classificação local. Use as mesmas opções de risco no início do trabalho. O texto da tarefa não vai para a telemetria. Um manifesto de contexto não altera o workflow de outro comando.
- Use `--feature F --requirement R1` para selecionar o requisito. Em SPEC, PLAN e TASKS, separe seções com títulos exatos como `## R1`. Deixe regras compartilhadas no início ou sob títulos próprios de nível 2. Sem títulos estáveis ou com blocos de código cercados, o seletor mantém o documento. Com planejamento, inclui a seção correspondente de REQUIREMENTS.md. Consulte dependências e regras globais separadamente com `--spec`.
- Sem `--emit`, apenas metadados saem no terminal. `--known HASH` pode repetir-se para documentos confirmados no contexto atual. Conteúdo alterado recebe outro hash. O cache guarda manifestos, não a memória da conversa. O limite inclui o conteúdo emitido e uma margem aproximada. A seleção não descarta silenciosamente um controle para caber no orçamento.

| Fase de contexto | Documentos da feature | Uso |
|---|---|---|
| discovery | Mapa e índice, se presentes | Identificar escopo |
| requirements | SPEC | Refinar critérios |
| planning | SPEC e PLAN | Escolher abordagem |
| implementation | SPEC, TASKS e STATE | Executar a tarefa |
| verification | SPEC, TASKS e STATE | Comprovar aceite |
| full | Os quatro, quando existentes | Compatibilidade e visão completa |

O tipo filtra Skills dentro da fase. Controles de risco e inclusões explícitas continuam presentes. As fases de contexto são independentes dos estados do requisito.

<a id="revisao-de-seguranca"></a>
## Revisão de segurança

Exemplo para um requisito R1 na feature F cuja única exposição é autorização. Mescle o trecho no HARNESS.json do produto, preservando comandos de aceite, unitários, E2E e mutação. Implemente o teste indicado no produto. O arquivo SECURITY.md em .agents/specs descreve a política local. Um modelo está em `.agents/skills/security/assets/SECURITY.template.md`.

```json
{
  "security": {"requirements": {"R1": ["authorization"]}},
  "tools": {
    "tenant_tests": {"category": "security", "argv": ["python", "-m", "unittest", "tests.test_permissions"]}
  }
}
```

```sh
python .agents/harness/harness.py context --feature F --requirement R1 --task "corrigir autorização"
# Somente após aprovação efetiva do escopo
python .agents/harness/harness.py transition F R1 in_progress --task "corrigir autorização" --approved
```

Após a implementação, salve `.agents/specs/features/F/security/R1.json`. Inclua exatamente os controles do manifesto. Cada entrada aponta para uma ferramenta de categoria security e efeito check. O status PASS declara a revisão. O CLI precisa executar a ferramenta com sucesso.

```json
{"requirement":"R1","controls":{"authorization":{"status":"PASS","tool":"tenant_tests"}}}
```

```sh
python .agents/harness/harness.py transition F R1 implemented
python .agents/skills/security/scripts/validate_security_report.py F R1
python .agents/harness/harness.py verify F R1 --trust-project-tools
python .agents/harness/harness.py audit --strict
```

- FAIL e NOT_VERIFIED bloqueiam. NOT_APPLICABLE exige `reason`, `approved_by` e checagem compensatória. É proibido para controles explicitamente obrigatórios.
- RISK_ACCEPTED exige o mesmo, autorização explícita em `security.exceptions` por requisito e controle, mais `expires` no formato AAAA-MM-DD. A exceção vence no início da data em UTC. A auditoria revê a validade. Para regularizar, reabra o requisito e gere evidência nova.
- A política aceita `--control` repetível. Os nomes são os arquivos de referência sem extensão. O risco anterior é preservado ao reabrir. Novos riscos detectados na Spec exigem revisão. O Harness não autentica identidades, não prova a qualidade dos testes e não substitui aprovação externa. Para trabalhos sensíveis iniciados em versões anteriores, reinicie o fluxo com a política atual.
- Use o [schema](../skills/security/assets/security-report.schema.json) para edição e o script de validação para checar regras locais. A auditoria confere relatório, contexto e ferramentas dos novos recibos. Guarde relatórios sem segredos no Git.

## Ferramentas externas opcionais

Veja `.agents/skills/security/assets/scanners.json`. Instale e fixe versões revisadas de Semgrep e Trivy na CI. Copie a regra de exemplo semgrep.yml dos assets para security/semgrep.yml e adapte-a à stack. Mescle os comandos escolhidos em tools e vincule-os ao aceite do requisito para que sejam executados. O exemplo cobre análise estática, dependências e segredos. Configure cache, rede e atualização das bases no ambiente de execução.

O inventário CycloneDX escreve um arquivo e deve rodar separadamente, fora do gate, após criar o diretório de estado com uma chamada de contexto.

```sh
python .agents/harness/harness.py context --kind general
python .agents/harness/harness.py tool inventory --trust-project-tools --approved
```

Armazene o SBOM como artefato controlado da CI. Os exemplos não instalam scanners, não são executados por padrão e não oferecem cobertura completa.

## CLI reference
Run from your project root. Python 3.10+; no external libraries.

- Discover context: `python .agents/harness/harness.py context --kind new_feature --feature AUTH-001 --spec BUSINESS_RULES.md --emit`.
- Use `--skill` and `--reference skill:references/name.md` only when needed. Omit `--emit` for a metadata manifest. `--task` provides a local, best-effort classification hint; explicit kind takes precedence and risk remains additive.
- Configure project-owned `.agents/specs/HARNESS.json` (optional; never overwritten). Defaults use JSON-compatible YAML, parsed with the Python standard library. Do not use YAML-only syntax in them.
- Start: `python .agents/harness/harness.py transition AUTH-001 REQ-AUTH-001 in_progress --kind new_feature`.
- Mark code implemented: `python .agents/harness/harness.py transition AUTH-001 REQ-AUTH-001 implemented`.
- Verify: `python .agents/harness/harness.py verify AUTH-001 REQ-AUTH-001 --trust-project-tools`.
- Audit: `python .agents/harness/harness.py audit` (add `--strict` to reject legacy receipts; `--fresh` only when historical receipts should match today's source snapshot).

Example HARNESS.json (replace every command with a genuine project-owned test, select exact relevant checks; placeholders do not pass automatically):

```json
{
  "context": {"budget_tokens": 16000},
  "source_paths": ["src", "tests", ".agents/specs"],
  "tools": {
    "unit": {"argv": ["python", "-m", "unittest", "discover", "-s", "tests"], "category": "unit"},
    "e2e": {"argv": ["python", "tests/e2e.py"], "category": "e2e"},
    "mutation": {"argv": ["python", "tests/mutation.py"], "category": "mutation"},
    "auth_acceptance": {"argv": ["python", "tests/auth_acceptance.py"], "category": "acceptance"}
  },
  "acceptance": {"REQ-AUTH-001": ["auth_acceptance"]},
  "additional_required_categories": []
}
```

Project tests must genuinely test the declared behavior. Tools run as argv (no shell), in project root, with a timeout. They are trusted code, not sandboxed; review dependencies and configuration before declaring trust. Declared write/external tools require `--approved` on `tool` invocations and are forbidden in quality gates. Approval flags record a declaration, not authenticated identity.

Required test categories are unit, e2e and mutation; genuinely inapplicable categories need an explicit state `test_waivers` entry with nonempty `reason` and `approved_by`. Requirement-specific acceptance commands are always required. Gate commands must return nonzero on failure; output is not captured in persistent logs. Re-run failing commands manually for diagnostics.

Commit durable `features/<ID>/evidence/*.json` and STATE.json as appropriate. Add `.agents/.harness-state/` and `.agents/.my-sdd-backups/` to project gitignore (volatile metadata and backups; installer does not edit your gitignore).

The token estimator is approximate (UTF-8 bytes/3 with framing overhead), not a model tokenizer. Source fingerprints cover explicit source_paths (default entire project except common generated/volatile paths, secrets named .env*, and symlinked directories). The root contract, Specs and installed Harness are always included. Include relevant source, tests and other configuration. Reduce scope for large repositories; review exclusions. A receipt proves recorded command results and source consistency, not semantic completeness or cryptographic attestation. A coding agent with unrestricted filesystem/shell access can bypass or forge local controls; enforce review, protected CI, isolated execution and trusted policies externally. The CLI never controls other agents' tool interfaces automatically.

## Regras de negócio

A adoção é opcional. Copie BUSINESS_RULES.template.md para .agents/specs/BUSINESS_RULES.md.
Use um título de nível 2 por regra, seguido de Revision (inteiro positivo), Status
(draft ou approved) e Risk (low, medium, high ou critical), nessa ordem. Mantenha
o texto normativo dentro da seção. Em SPEC.md, use um título exato e uma linha de vínculos.

```markdown
## REQ-AREA-001
Business-Rules: BR-AREA-001 BR-AREA-002
```

O contexto por requisito inclui só as regras vinculadas. Pedir explicitamente
--spec BUSINESS_RULES.md inclui o catálogo completo. Teste na raiz do my-SDD.

```sh
python .agents/harness/harness.py index
python .agents/harness/harness.py rules validate
python .agents/harness/harness.py rules impact --rule BR-SDD-001
python .agents/harness/harness.py context --feature MYSDD-005 --requirement REQ-RULE-001 --phase verification --emit
python .agents/harness/harness.py rules coverage
python .agents/harness/harness.py rules stale
```

O vínculo aponta para a regra vigente. O recibo registra a revisão e o hash observados.
Coverage mede vínculos e recibos por regra, sem inferir cobertura de linhas ou suficiência
dos testes. Stale retorna 1 quando há evidência desatualizada em requisito verificado.
Atualize a revisão ao mudar a regra. Reabra os requisitos afetados via transition,
reconcilie implementação e testes, preencha o [relatório](../skills/verification/assets/VERIFICATION_REPORT.md)
e execute verify com os comandos de aceite do projeto. Regras em rascunho não podem ser vinculadas.

Para repetir verificações históricas sem mudar regras, verify aceita --recheck com
--trust-project-tools. A opção exige recibo anterior válido e repete todos os comandos.
Uma falha conserva o último recibo válido e retorna erro. A auditoria --strict --fresh
também exige a árvore atual. Revisões são declarações locais, sem autenticação de identidade.
