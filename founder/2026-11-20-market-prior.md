# Decidir: escopo do market prior com a base da Receita e o Google Maps

Prazo: 2026-11-23. Sem resposta: sigo com o binding do CRM; receita-cnpj e google-maps esperam.

1. Que dados de sócios (QSA) a base da Receita usa?
   - A: carga e busca cadastral sem sócios; sócios só depois de revisão jurídica (recomendado). Ganho: nenhum dado pessoal na base local. Risco: o dono de empresa pequena não aparece.
   - B: consulta unitária de sócios com finalidade registrada, depois da revisão jurídica. Ganho: acha o decisor da PME. Risco: dado pessoal e base legal a sustentar.
2. Projeto e faturamento no Google para a Places API?
   - A: projeto dedicado da Orison com faturamento e teto de quota nas franquias gratuitas (recomendado). Ganho: localização e status no Google sem custo. Risco: cartão cadastrado; teto mal configurado gera cobrança.
   - B: adiar. Ganho: nada a configurar. Risco: sem dado de localização do Google.
3. Coordenadas pelo Nominatim (OpenStreetMap)?
   - A: adiar até haver uso para coordenadas (recomendado). Ganho: nada a operar. Risco: nenhum relevante agora.
   - B: uso avulso com cache local. Ganho: coordenadas permanentes e gratuitas. Risco: limite de 1 req/s.

Resposta:
