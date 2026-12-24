# Pagamentos

Calcule valor, moeda e pedido no servidor. Verifique assinatura sobre a mensagem original e confirme estado com o provedor. Aplique idempotência persistente e transições atômicas. Não libere benefícios pelo redirecionamento do navegador.

## Evidência esperada

Com provedor de teste verifique callbacks repetidos, concorrentes, expirados, fora de ordem e valores divergentes. Confirme uma única entrega e reconciliação de estorno.
