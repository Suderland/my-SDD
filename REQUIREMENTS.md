# my-SDD | Requisitos do framework

Versão 1.0.0 · [Acompanhamento](ROADMAP.md) · [Arquitetura](docs/ARCHITECTURE.md)

**Objetivo.** Um mantenedor instala práticas de engenharia reutilizáveis. Um agente carrega o contexto necessário, executa uma tarefa e entrega evidência verificável. Um revisor consegue identificar a regra, a implementação a validar e o teste responsável pelo aceite. As regras de negócio pertencem a cada projeto.

## Papéis e limites

O mantenedor aprova alterações de escopo, configura comandos confiáveis e define prioridades. O agente executa tarefas e registra bloqueios pelo Harness. O revisor inspeciona critérios, recibos e CI. A ferramenta funciona localmente com Python 3.10+ e biblioteca padrão. Não requer credenciais de provedor de IA. Não cria contas, decisões de negócio ou deploys.

## Contrato funcional

### RF-SDD-01

**Contexto seletivo** · REQ-HARNESS-001. A partir de tipo, feature e referências, carregar contrato e insumos versionados. Acima do orçamento, parar e explicar a falha. Registrar metadados sem armazenar o prompt. [Especificação](.agents/specs/features/MYSDD-002/SPEC.md).

### RF-SDD-02

**Execução controlada** · REQ-HARNESS-002. Limitar comandos ao registro, aplicar timeout, verificar confiança e serializar alterações de estado. Um comando desconhecido ou sem autorização deve falhar antes de executar.

### RF-SDD-03

**Evidência** · REQ-HARNESS-003. Exigir vínculo entre requisito, plano e tarefa. Para verificar, executar aceite próprio, testes obrigatórios e validação de estabilidade do código. Falha, mudança de fonte ou adulteração de recibo impedem o aceite. A auditoria estrita distingue registros históricos de evidência atual.

### RF-SDD-04

**Instalação incremental** · REQ-HARNESS-004. Inicializar, consultar e atualizar projetos com pacotes opcionais. Preservar as especificações e os pacotes já instalados. Detectar conflitos em arquivos gerenciados. Testar migração, cópia de segurança e rejeição de caminhos inseguros.

### RF-SDD-05

**Aplicações com IA** · REQ-HARNESS-005. Disponibilizar competências e um exemplo opcional de execução independente de fornecedor. Separar as verificações de engenharia dos controles da aplicação. Rejeitar entradas inválidas e ações com efeito externo sem autorização.

### RF-SDD-06

**Planejamento e progresso** · REQ-PLAN-001. Instalar com `--planning`, preservar documentos próprios, mapear cada referência para um requisito técnico e uma sprint, consultar dependências e gerar um painel determinístico. Um projeto sem a opção mantém o fluxo anterior. Ciclos, prioridades desconhecidas, itens sem vínculo e relatórios desatualizados falham na auditoria. Somente recibos válidos dão crédito de execução. [Especificação](.agents/specs/features/MYSDD-003/SPEC.md) · [Testes](tests/test_planning.py).

### RF-SDD-07

**Contexto progressivo** · REQ-CTX-001. Gerar índices de Skills e Specs, limitar a fase e o requisito, deduplicar conteúdo por hash e medir economia sem omitir restrições. Risco sobrevive à classificação ambígua.

### RF-SDD-08

**Revisão por risco** · REQ-SEC-001. Exigir declaração de aprovação, relatório por controle, limites de exceção e testes de segurança executados para riscos aplicáveis. Recusar evidência ausente ou vencida.

### RF-SDD-09

**Stacks e ferramentas** · REQ-PACK-001. Instalar seis packs opcionais, preservar configurações em update e executar verificações externas registradas. Documentar o fluxo com diagramas e medições.

## UML de domínio

```mermaid
classDiagram
    class Sprint {
        id
        fase
        versao
    }
    class Item {
        referencia
        prioridade
        pontos
    }
    class Requisito {
        id
        estado
    }
    class Tarefa {
        id
    }
    class Recibo {
        instante
        snapshot
        resultado
    }
    Sprint "1" o-- "*" Item
    Item "*" --> "*" Item : depende de
    Item "1" --> "1" Requisito : rastreia
    Requisito "*" --> "1..*" Tarefa
    Requisito "1" --> "*" Recibo
```

## UML de sequência

```mermaid
sequenceDiagram
    actor A as Agente
    participant H as Harness
    participant T as Testes
    participant E as Estado
    participant P as Planejamento
    A->>H: Solicitar verificação
    H->>P: Validar vínculos e dependências
    H->>T: Executar comandos registrados
    T-->>H: Resultados
    alt Testes aprovados e fontes estáveis
        H->>E: Gravar recibo e estado verificado
        H->>P: Regenerar índices e roadmap
        P-->>A: Progresso atualizado
    else Falha
        H-->>A: Diagnóstico sem crédito
    end
```

## Regras de qualidade e manutenção

- O comando de auditoria deve retornar falha se o plano divergir dos estados ou do documento gerado. Só o CLI de atualização reescreve o painel explicitamente.
- O plano não armazena senhas, saídas de testes nem conteúdo do usuário. Motivos de bloqueio aparecem no Git, portanto use apenas identificadores e descrições não sensíveis.
- A verificação local depende de comandos confiáveis. Revisão por pares e execução em CI continuam necessárias. Recibos históricos documentam uma versão. A opção `--fresh` exige que todos correspondam à árvore atual.
- A v0.2 introduziu o Harness e os pacotes para IA. A v0.3 acrescenta planejamento opcional e a validação de rastreabilidade.

### RF-SDD-10

**Regras por requisito** · REQ-RULE-001. Validar vínculos e revisões, recortar contexto, registrar hashes e sinalizar mudanças pelo CLI. Manter compatibilidade com projetos sem regras. [Spec](.agents/specs/features/MYSDD-005/SPEC.md).

### RF-SDD-11

**Descoberta proporcional** · REQ-DISC-001. Ajustar a entrevista às decisões pendentes antes da implementação. [Spec](.agents/specs/features/MYSDD-006/SPEC.md).

### RF-SDD-12

**Produto e experiência** · REQ-PRODUCT-001. Compor comandos e modos, gerar modelos opcionais, preservar decisões existentes e iniciar protótipo offline. [Spec](.agents/specs/features/MYSDD-007/SPEC.md).

### RF-SDD-13

**Prontidão e impacto** · REQ-READY-001. Verificar critérios e relações entre objetivos, regras, jornadas e requisitos. Impedir início e conclusão com lacunas em projetos aderentes. Manter o fluxo legado. [Spec](.agents/specs/features/MYSDD-008/SPEC.md).

### RF-SDD-14

**Perfis** · REQ-PROFILE-001. Selecionar competências por projeto e tarefa com contexto compacto. [Spec](.agents/specs/features/MYSDD-009/SPEC.md).

### RF-SDD-15

**Reuso e contexto incremental** · REQ-REUSE-001. Revisar métodos e medir contexto sem relaxar controles. [Spec](.agents/specs/features/MYSDD-010/SPEC.md).

### RF-SDD-16

**Índice local de código** · REQ-INDEX-001. Consultar símbolos, dependências, testes e requisitos com atualização incremental. [Spec](.agents/specs/features/MYSDD-011/SPEC.md).
