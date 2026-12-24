# Sessões

Renove a sessão ao autenticar e elevar privilégios. Defina inatividade e validade absoluta. Invalide sessão e refresh tokens no logout. Cookies de sessão usam Secure, HttpOnly e SameSite compatível com o fluxo. Proteja operações com credenciais automáticas contra CSRF usando tokens ou validação robusta de origem conforme a arquitetura.

## Evidência esperada

Com relógio controlado verifique expiração, revogação, rotação e rejeição de alteração sem prova CSRF. Confirme o fluxo legítimo entre origens previstas.
