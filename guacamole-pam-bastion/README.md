# Bastion Host / Acesso Privilegiado (PAM) — Apache Guacamole + SSO

## Objetivo
Centralizar o acesso administrativo remoto (RDP/SSH) em um **Bastion Host** containerizado, eliminando a exposição direta de portas de gerenciamento e exigindo autenticação via **Microsoft 365 / Entra ID (SSO + MFA)**.

## Stack
- **Apache Guacamole** (Docker / Rocky Linux)
- **Nginx** (Proxy Reverso com HTTPS / TLS)
- **Microsoft Entra ID / Office 365** (Single Sign-On)

## Controles de Segurança Aplicados
- Bloqueio de acesso direto às portas RDP (3389) e SSH (22) a partir da rede de usuários.
- Exigência de MFA herdada do provedor de identidade (Entra ID).
- Rastreabilidade centralizada de sessões administrativas.
