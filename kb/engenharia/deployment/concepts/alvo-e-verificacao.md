# Alvo e verificação de deployment

> **Propósito**: distinguir ferramenta instalada, conexão autorizada e entrega
> técnica comprovada.
>
> **Confiança**: 0.85 — fonte primária e ajuda conferidas; sem teste
> operacional.
>
> **Fonte**: decisão do Nobel de 08-11-2026; diretriz de criação da Elpis; ajuda
> Vercel 65.12.1 e Netlify 27.16.2, referências deste domínio.
>
> **Validado em**: 08-11-2026.

## Alvo composto

O alvo combina provedor, principal, conta/equipe, projeto/site, diretório,
revisão ou artefato e ambiente. Uma pasta com código não prova o vínculo remoto.
A resolução deve corresponder ao pedido antes da primeira mutação.

O binding liga uma execução autorizada à conta concreta. CLI é transporte;
agente é papel. Nenhum deles concede permissão ou autoridade. Credential ceiling
compara o alcance real da credencial com a delegação, inclusive em leitura.
Flags de escopo e listas de tools não reduzem a credencial.

## Efeito e resultado

Preview/draft cria um deployment remoto e transfere conteúdo. Pode gerar custo e
exposição pública. Build local executa scripts; configurar o CLI pode alterar
arquivos locais. Esses efeitos entram no Action Contract.

A publicação técnica não prova adoption, outcome ou autoridade de writeback na
aplicação. Os gates institucionais continuam com `campo/implantacao` e
`conselho/competencia-decisoria`.

## Evidência de conclusão

Concluir exige identidade do deployment, correspondência com o alvo, estado
terminal e critério funcional acordado. Verificar a aplicação somente por
requisição permitida, sem criar bypass ou alterar proteção para obter um sucesso
artificial. URL existente ou comando com exit 0 não bastam.

No timeout ou erro de rede, o efeito pode ter ocorrido. Consultar estado antes
de retry; resultado ambíguo fica INDETERMINADO. Evitar duplicar deploy por
tratar erro de transporte como ausência de mutação.

## Evidência e retenção

Registrar o mínimo no workspace da aplicação: alvo, referência de conteúdo,
aprovação, invocação sem segredo, deployment id, estado e resultado do teste.
Não copiar credenciais, payloads sensíveis nem logs integrais para a Elpis.
Inventários de abstração são temporários; conhecimento útil é destilado e o
registro de ativos retém apenas proveniência compacta e limites.
