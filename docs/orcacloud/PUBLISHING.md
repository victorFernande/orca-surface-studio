# Preparação para Orca Cloud

**Estado atual: somente rascunho local.** Não criar ficha, conectar repositório,
ativar variável, criar tag ou publicar release nesta etapa.

## Campos preparados

Use `metadata.json` como ficha interna de revisão, não como corpo pronto da API.
Nome: Orca Surface Studio. Candidata: 0.16.6. Capacidade proposta: Page. Alvo
inicial proposto: Windows. Versão mínima proposta: OrcaSlicer 2.5.1 com SDK Python.
Descrição: `ORCACLOUD_BILINGUAL.md`. Changelog: `RELEASE_NOTES.md`.
Ícone: `icon.png`. Capa: `thumbnail.png`. Mídia adicional: `media.json`.

O guia oficial permite arquivos Python/wheel, ícone raster e descrição com
imagens. A ficha tem controles de versão, compatibilidade, tags e visibilidade.
Esses campos deverão ser conferidos na conta quando a liberação for autorizada.
[Guia oficial](https://cloud.orcaslicer.com/wiki/#create-a-plugin).

## Reproduzir o kit sem publicar

```powershell
python scripts/build_and_install.py
python scripts/prepare_orcacloud_draft.py
```

Saída padrão: `dist/orcacloud-draft-0.16.6/` e o ZIP de mesmo nome. Verifique o
manifesto e `SHA256SUMS.txt` antes de compartilhar. O ZIP é um envelope de revisão;
não é o arquivo que se envia como plugin.

`plugin/orca_wave_generator_win.py` é a cópia proposta para o primeiro alvo
Windows. O nome interno legado é preservado; o nome público permanece Surface
Studio. Os arquivos `_any.py` e wheel em `engineering-candidates/` são candidatos
de engenharia, não uma declaração de suporte validado a todos os sistemas.
Não enviar simultaneamente todas as alternativas como se fossem plugins distintos.

O kit só copia software construído, textos e mídia listada. Não inclui modelos
privados, perfis de impressora, chaves, G-code de impressão ou temporários.
As capturas marcadas como componente são ilustrações de interface local.

## Integração futura com GitHub

A política `publication-policy.json` e a variável de aprovação continuam
desativadas. O publicador atual ainda usa uma rota genérica antiga. Antes de
habilitá-lo, será necessário vinculá-lo à URL específica da ficha Surface Studio,
com seu UUID confirmado e versão superior à existente. Não copiar o identificador
de Crochet, Box ou qualquer outro plugin.

O fluxo oficial usa uma credencial temporária do GitHub; não requer guardar
token pessoal. A rota específica está no
[guia de publicação](https://cloud.orcaslicer.com/wiki/#publish-from-github).
Nenhuma credencial ou pedido de publicação é usado pelo preparador local.

A criação da ficha aciona análise automática. Isso também fica para a etapa
autorizada: o presente kit não afirma que essa análise ocorreu ou foi aprovada.
