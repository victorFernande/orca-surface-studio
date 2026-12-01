# Orca Surface Studio

**EXPERIMENTAL — USE POR SUA CONTA E RISCO. Movimentos não planares podem causar
colisões, danificar a impressora e perder a peça. Confira as folgas e acompanhe
toda a impressão. Nunca deixe a impressora sem supervisão.**

**A contagem e a numeração de camadas exibidas no Orca ou no gerenciador da
impressora podem ficar incorretas com trajetórias não planares.**

Explore trajetórias inclinadas e curvas em um fluxo guiado dentro do OrcaSlicer.
O Surface Studio utiliza o perfil selecionado e preserva o projeto original ao
preparar uma cópia de estudo e um G-code para o Preview.

## Como usar

1. Selecione um modelo que já esteja na bandeja ativa.
2. Escolha a peça inteira ou pinte as áreas compatíveis.
3. Calcule o movimento. Acompanhe o progresso por etapas e o tempo restante
   estimado. Cancelar interrompe esse cálculo, não uma impressão real.
4. Confira o movimento no Preview do Orca e revise os envios suportados.

A candidata inclui o limite de altura da curva: **0,1 a 5,0 mm**, em passos de
**0,1 mm**, com **padrão de 5,0 mm** para cálculos novos. É um limite geométrico
por camada curva, não uma medição da folga do cabeçote.

## Compatibilidade e limitações atuais

- Windows primeiro, com uma versão compatível do **OrcaSlicer 2.5.1** e seu SDK
  Python. Testes de CI em Linux/macOS não comprovam interface nativa ou impressão.
- O envio direto atende somente **OctoPrint**. O envio normal não seleciona o
  arquivo nem inicia a impressão. Klipper/Moonraker e outros adaptadores ainda
  não foram implementados.
- Peça inteira e áreas pintadas usam métodos diferentes. Nem toda parede,
  inclinação, cavidade ou modelo é compatível; certas combinações são recusadas.
- Progresso e tempo são estimativas. Modelos complexos podem levar vários
  minutos. A validação nativa e física desta candidata continua pendente.
- Preview e confirmação de risco não certificam deposição, transições ou folga
  do cabeçote instalado. Esta versão não está pronta para produção.

## Permissões e dados

O fluxo lê o projeto, as malhas e os temporários de fatiamento, grava sua cópia
no armazenamento do plugin e pode executar o próprio Orca em segundo plano.
Envios suportados precisam de acesso à rede. Avalie as permissões diretamente
no Orca; o plugin não as aprova automaticamente.

O visor e os textos dos avisos são locais. A instalação inicial de dependências
e os envios podem precisar de internet. Os avisos têm português, inglês,
espanhol, italiano, francês, alemão e japonês; isso não significa que toda a
interface esteja traduzida nesses sete idiomas.

Código e problemas: https://github.com/victorFernande/orca-surface-studio

Licença MIT. Por @VictorFernande. Projeto independente, sem endosso do OrcaSlicer
ou de fabricantes de impressoras.

*Rascunho de descrição da candidata 0.16.6. Não enviado ao Orca Cloud.*
