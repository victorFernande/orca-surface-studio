# Orca Surface Studio

**EXPERIMENTAL — USE AT YOUR OWN RISK. Non-planar motion can cause collisions,
damage the printer and ruin the part. Check head clearance and supervise the
entire print. Never leave the printer unattended.**

**Layer counts and layer numbers shown in OrcaSlicer or the printer manager
may be inaccurate for non-planar toolpaths.**

Explore inclined and curved toolpaths in a guided workspace inside OrcaSlicer.
Surface Studio uses the selected printer profile and keeps the original project
while preparing a study copy and a G-code Preview.

## Workflow

1. Select a model already on the active plate.
2. Choose the whole part or paint eligible areas.
3. Calculate the movement. Follow the estimated stage progress and remaining
   time; Cancel stops this calculation, not a real printer job.
4. Inspect the resulting movement in Orca's Preview and review supported uploads.

The candidate includes a maximum curve-height control, from **0.1 to 5.0 mm**
in **0.1 mm increments**, with a **5.0 mm default** for new calculations.
This is a geometric limit per curved layer, not a measured head-clearance value.

## Current compatibility and limits

- Windows first, with a compatible OrcaSlicer **2.5.1** build providing the Python
  plugin SDK. Linux/macOS checks in CI do not establish native UI or print support.
- Direct upload currently supports **OctoPrint only**. Normal upload does not
  select the file or start printing. Klipper/Moonraker and other upload adapters
  are not implemented yet.
- Whole-part planning and painted-area contouring use different methods. Not
  every wall, slope, cavity or model is supported; some combinations are rejected.
- Calculation progress and time are estimates. Complex models can take several
  minutes. New native and physical validation remains pending for this candidate.
- A Preview or an accepted risk warning does not certify deposition, transitions
  or clearance around the installed head. This is not a production-ready release.

## Permissions and data

The workflow reads project/model and temporary slicing files, writes its working
copy in plugin storage, and may run the installed OrcaSlicer in the background.
Supported uploads need network access. Evaluate permissions directly in Orca;
the plugin does not automatically approve them.

The viewer and warning translations are local. Initial dependency installation
and printer uploads can require network access. Warning texts are available in
Portuguese, English, Spanish, Italian, French, German and Japanese; the entire
interface is not translated into all seven languages.

Source and issue tracker: https://github.com/victorFernande/orca-surface-studio

License: MIT. By @VictorFernande. Independent project, not endorsed by OrcaSlicer
or any printer manufacturer.

*Prepared listing draft for candidate 0.16.6. Not submitted to Orca Cloud.*


---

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
