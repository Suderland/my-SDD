# Requisitos do projeto

## Objetivo e limites

Descreva quem usa, o problema, o resultado esperado, as exclusões, as restrições e a métrica de sucesso.

## Fluxo

Substitua o exemplo pelo fluxo principal e pelos caminhos de erro.

```mermaid
sequenceDiagram
    actor User as Usuário
    participant App as Aplicação
    participant Store as Repositório
    User->>App: Solicita operação
    App->>App: Valida permissões e dados
    alt Aceita
        App->>Store: Persiste mudança
        Store-->>App: Confirma
        App-->>User: Entrega resultado
    else Rejeitada
        App-->>User: Explica a restrição
    end
```

## Catálogo

Crie um título de terceiro nível com a referência de negócio. Na linha seguinte inclua o ID técnico, comportamento, exceções e aceite mensurável. Vincule esse par no plano. Mantenha as regras específicas em SPEC.md.

## Qualidade e revisões

Registre limites de desempenho, segurança, disponibilidade, recuperação, acessibilidade e as decisões que alteraram o escopo.
