# Navegador

Aplique HTTPS. Habilite HSTS depois de validar a cobertura TLS. Defina CSP compatível com a aplicação, frame-ancestors e nosniff. Configure referrer e cache privado para respostas sensíveis.

## Evidência esperada

Inspecione respostas no proxy final, incluindo erros, e valide páginas legítimas antes de impor CSP. APIs sem HTML têm superfície diferente de páginas navegáveis.
