# Índice local de código

## REQ-INDEX-001

Localizar classes, métodos, dependências e testes por símbolo. Relacionar IDs de requisitos explícitos. Atualizar por hash, limitar resultados e sinalizar incerteza. Manter reuse e context sem dependência de IA.

Em Python, preservar módulos e aliases explícitos e a classe de self/cls. Uma chamada importada sem definição correspondente deve ficar sem resolução, sem criar recursão local. Recalcular vínculos ao excluir um módulo e invalidar o cache anterior. Manter o padrão REQ-*.
