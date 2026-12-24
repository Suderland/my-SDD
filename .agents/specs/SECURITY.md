# Segurança do my-SDD

O CLI local usa código e configurações revisados. O operador controla o repositório, portanto recibos locais não autenticam identidades. Exija revisão em CI confiável antes de promover artefatos. Não envie prompts, valores de segredos ou saídas privadas à telemetria.

| Limite | Falha relevante | Evidência |
|---|---|---|
| Seleção | Perder o risco de autorização ao corrigir um bug | ContextTests.test_mixed |
| Revisão | Aceitar relatório incompleto, alterado ou vencido | ReviewTests |
| Instalação | Substituir Specs, perder pacotes ou aceitar ferramenta ausente | PackTests e UpgradeTests |

Não há exceções pré-autorizadas para o framework. Verifique comandos de terceiros antes da execução. Em incidente, interrompa a publicação, preserve identificadores de evidência, revogue credenciais expostas e restaure a última versão revisada.
