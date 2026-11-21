# Revisão e CI

> **Fonte**: ficha aprovada em 21-11-2026 e GitHub CLI 2.105.0.

O trabalho começa em branch local. O Nobel faz o push; depois o operador abre o
pull request com `--head`, acompanha checks e reúne revisão. Merge e revert
exigem concessão do Nobel. O operador acompanha e cancela runs; disparar ou
reexecutar workflow exige concessão, pois pode publicar em produção.

O binding `github-conta` deve estar DENTRO antes de qualquer chamada; a task de
validação comprova identidade e alvo. O guarda não transforma credencial em
authority. Repositórios de cliente exigem delegação registrada do cliente.

Versionamento de ativos da Elpis pertence à camada de criação. Deploy técnico
pertence a `engenharia/deployment`; implantação operacional e adoption ficam em
`campo/implantacao`.
