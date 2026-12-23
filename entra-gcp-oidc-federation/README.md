# Federação Cross-Cloud (OIDC) — Microsoft Entra ID & Google Cloud STS

## Objetivo
Eliminar o uso de chaves estáticas (Service Account Keys JSON) na comunicação entre Microsoft Entra ID e Google Cloud Platform (GCP), utilizando **Workload Identity Federation** com tokens OIDC.

## Arquitetura / Fluxo
```mermaid
sequenceDiagram
    participant PS as Script PowerShell
    participant Entra as Microsoft Entra ID
    participant STS as Google Cloud STS
    participant GCP as Recursos GCP

    PS->>Entra: 1. Solicita token JWT (OIDC)
    Entra-->>PS: 2. Retorna id_token/access_token assinado
    PS->>STS: 3. Envia token OIDC (Token Exchange)
    STS-->>PS: 4. Retorna token federado temporário
    PS->>GCP: 5. Acessa API/recurso com menor privilégio
