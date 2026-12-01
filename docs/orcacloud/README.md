# Orca Surface Studio — kit de pré-publicação

Preparado em 01/12/2026 para a candidata **0.16.6**. **Não publicado no Orca Cloud.**

| Material | Arquivo |
|---|---|
| Ficha interna, sem UUID e sem autorização | `metadata.json` |
| Texto em português | `LISTING_PT.md` |
| Texto em inglês | `LISTING_EN.md` |
| Descrição bilíngue para revisão | `ORCACLOUD_BILINGUAL.md` |
| Notas da candidata | `RELEASE_NOTES.md` |
| Pendências de liberação | `CHECKLIST.md` |
| Processo e limites do kit | `PUBLISHING.md` |
| Galeria local | `PREVIEW.html` |
| Ícone, capa e banners | `../../assets/orcacloud/` |

Os textos informam o possível erro no count de layers, o risco de colisão,
o caráter experimental, o alvo Windows e o envio atual somente por OctoPrint.
Não prometem remoção de degraus em qualquer modelo, compatibilidade universal,
fim da impressão ou folga de cabeçote certificada.

Gere os pacotes com o construtor existente e rode
`python scripts/prepare_orcacloud_draft.py`. O preparador monta um diretório e
um ZIP com manifesto e SHA-256, sem rede ou contato com a impressora. Os textos
e imagens ficam prontos para revisão; os bloqueios de publicação permanecem.

Os avisos sobre camadas no software são distribuídos pelos pacotes de idiomas.
O restante da preparação não altera os movimentos do G-code.
