# Autenticação

Delegue credenciais a provedores ou bibliotecas mantidas. Para senhas locais siga NIST SP 800-63B-4: mínimo 15 caracteres como fator único, 8 se restritas a MFA, sem composição arbitrária. Bloqueie senhas comprometidas e prefira Argon2id com salt único. Exija MFA para privilégios elevados, reautenticação para mudanças críticas e confirmação do canal de recuperação.

## Evidência esperada

Verifique que mensagens e tempos de recuperação não enumeram contas. Um token de recuperação aleatório e vinculado à finalidade expira e só funciona uma vez. Confirme que credenciais antigas foram invalidadas conforme a política.
