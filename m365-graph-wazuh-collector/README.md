# Coletor Python — Microsoft Graph API + Wazuh 4.9.0

## Objetivo
Automatizar a coleta de métricas de uso e cotas do Microsoft 365 (OneDrive / Exchange) via **Microsoft Graph API** e ingerir os eventos em JSON no **Wazuh SIEM 4.9.0** para alertas proativos e governança.

## Arquitetura
1. **App Registration no Entra ID** com permissão de aplicativo `Reports.Read.All` (somente leitura).
2. **Coletor em Python** executa requisição autenticada na Graph API, converte o retorno e grava em `/var/ossec/logs/m365_usage.json`.
3. **Wazuh Manager** lê o arquivo via bloco `<localfile>` (`json`).
4. **Regras customizadas** (`local_rules.xml`) geram alertas quando o uso ultrapassa o limite configurado.

## Exemplo de Configuração (Sanitizado)
```json
{
  "tenant_id": "<SEU_TENANT_ID>",
  "client_id": "<SEU_CLIENT_ID>",
  "client_secret": "<USE_VARIAVEL_DE_AMBIENTE>",
  "output_file": "/var/ossec/logs/m365_usage.json"
}
