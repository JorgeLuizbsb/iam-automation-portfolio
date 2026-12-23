<#
.SYNOPSIS
    Valida a troca de token OIDC do Microsoft Entra ID por um token federado no Google Cloud STS.
.DESCRIPTION
    Exemplo sanitizado para demonstração de Workload Identity Federation (sem chaves estáticas).
#>

# Variáveis de ambiente (nunca deixe credenciais reais fixas no código)
$TenantId     = $env:AZURE_TENANT_ID       # Ex: "00000000-0000-0000-0000-000000000000"
$ClientId     = $env:AZURE_CLIENT_ID       # Ex: "11111111-1111-1111-1111-111111111111"
$ClientSecret = $env:AZURE_CLIENT_SECRET   # Use variável de ambiente ou Managed Identity
$Scope        = "api://$ClientId/.default"
$GcpAudience  = $env:GCP_WIF_AUDIENCE      # Ex: "//iam.googleapis.com/projects/123456789/locations/global/workloadIdentityPools/entra-pool/providers/entra-provider"

if (-not ($TenantId -and $ClientId -and $ClientSecret -and $GcpAudience)) {
    Write-Error "Defina as variáveis de ambiente AZURE_TENANT_ID, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET e GCP_WIF_AUDIENCE."
    exit 1
}

# 1. Solicita token OIDC ao Microsoft Entra ID
$EntraTokenUrl = "https://login.microsoftonline.com/$TenantId/oauth2/v2.0/token"
$EntraBody = @{
    grant_type    = "client_credentials"
    client_id     = $ClientId
    client_secret = $ClientSecret
    scope         = $Scope
}

Write-Host "1/2 Solicitando token OIDC ao Microsoft Entra ID..." -ForegroundColor Cyan
$EntraResponse = Invoke-RestMethod -Method Post -Uri $EntraTokenUrl -Body $EntraBody -ContentType "application/x-www-form-urlencoded"
$OidcToken = $EntraResponse.access_token

# 2. Troca o token OIDC no Google Cloud STS
$GcpStsUrl = "https://sts.googleapis.com/v1/token"
$StsBody = @{
    grant_type           = "urn:ietf:params:oauth:grant-type:token-exchange"
    audience             = $GcpAudience
    scope                = "https://www.googleapis.com/auth/cloud-platform"
    requested_token_type = "urn:ietf:params:oauth:token-type:access_token"
    subject_token_type   = "urn:ietf:params:oauth:token-type:jwt"
    subject_token        = $OidcToken
} | ConvertTo-Json

Write-Host "2/2 Realizando Token Exchange no Google Cloud STS..." -ForegroundColor Cyan
$StsResponse = Invoke-RestMethod -Method Post -Uri $GcpStsUrl -Body $StsBody -ContentType "application/json"

Write-Host "Sucesso! Token federado obtido (expira em $($StsResponse.expires_in) segundos)." -ForegroundColor Green
