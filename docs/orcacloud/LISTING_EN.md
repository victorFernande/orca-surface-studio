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
