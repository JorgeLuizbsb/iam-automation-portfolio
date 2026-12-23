# PoC: Federação Multicloud (SAML & OIDC) — Microsoft Entra ID, AWS & Google Cloud

## Objetivo
Implementar uma Prova de Conceito (PoC) de federação de identidades multicloud utilizando o **Microsoft Entra ID** como provedor de identidade central (IdP Hub), eliminando o uso de credenciais estáticas (IAM Access Keys e Service Account Keys JSON) no acesso à **AWS** e ao **Google Cloud Platform (GCP)**.

## Arquitetura / Fluxo

```mermaid
sequenceDiagram
    participant User as Usuário / Script PowerShell
    participant Entra as Microsoft Entra ID (IdP Hub)
    participant AWS as AWS IAM (SAML 2.0)
    participant GCP as Google Cloud STS (OIDC)

    Note over User,AWS: Fluxo 1 — Federação SAML 2.0 (AWS)
    User->>Entra: 1. Autenticação (AWS Single-Account Access)
    Entra-->>AWS: 2. Envia SAML Response (Assertion)
    AWS-->>User: 3. sts:AssumeRoleWithSAML (sessão temporária)

    Note over User,GCP: Fluxo 2 — Federação OIDC (GCP)
    User->>Entra: 1. Solicita token JWT (OIDC)
    Entra-->>User: 2. Retorna token assinado
    User->>GCP: 3. Token Exchange (Workload Identity Federation)
    GCP-->>User: 4. Retorna token federado temporário
