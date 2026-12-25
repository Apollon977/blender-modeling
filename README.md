# Blender Modeling

An agent skill for building 3D models in Blender from reference images. It guides the agent through modeling, rendering, and visual checks, including silhouette comparisons and a second look at the saved scene. The skill instructions and reference guides are in Russian.

[View on skills.sh](https://www.skills.sh/apollon977/blender-modeling/blender-modeling) · [Installation](#installation) · [Example prompt](#example-prompt) · [Gallery](#gallery)

## Gallery

### AH-6M Little Bird · Aircraft 347

A post-mission render of the helicopter. The close-ups show wear around the cockpit entrance, the windshield framing, and the instrument panel.

[![AH-6M Little Bird in a front three-quarter view](gallery/little-bird/hero.png)](gallery/little-bird/hero.png)

| Front view                                                                                       | Cockpit                                                                                                 | Landing gear and mounts                                                                          |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| [![Windshield and nose](gallery/little-bird/windshield.png)](gallery/little-bird/windshield.png) | [![Instrument panel and flight controls](gallery/little-bird/panel.png)](gallery/little-bird/panel.png) | [![Landing skid and external mount](gallery/little-bird/gear.png)](gallery/little-bird/gear.png) |

[Cockpit entrance](gallery/little-bird/cabin.png) · [Center console](gallery/little-bird/console.png) · [Rear fuselage](gallery/little-bird/aft.png)

### Tracer · Version 5

Overwatch fan art. The full-body render shows the silhouette, while the portraits show the face with and without goggles.

<p>
  <a href="gallery/tracer/full.png"><img src="gallery/tracer/full.png" width="27%" alt="Full-body render of Tracer"></a>
  <a href="gallery/tracer/portrait.png"><img src="gallery/tracer/portrait.png" width="33%" alt="Tracer wearing orange goggles"></a>
  <a href="gallery/tracer/face.png"><img src="gallery/tracer/face.png" width="34%" alt="Front view of Tracer without goggles"></a>
</p>

[Three-quarter portrait](gallery/tracer/turn.png) · [All Tracer renders](gallery/tracer)

## Installation

Install Node.js to run `npx`. The agent needs access to Blender and permission to run it from the command line. The optional blind comparison script requires Node.js 22 or later.

To install the skill for Codex across all your projects, run

```bash
npx skills add Apollon977/blender-modeling --skill blender-modeling -a codex -g
```

To choose a different agent or installation location, run

```bash
npx skills add Apollon977/blender-modeling
```

## Example prompt

Attach reference photos in Codex and try this prompt.

> $blender-modeling Model the desk lamp in the attached photos. Match the shape of the shade and the gaps between the parts. Save the Blender scene, reopen the .blend file, and render front, side, and three-quarter views.

## What's included

- [Reference planning](skills/blender-modeling/references/reference-planning.md), [modeling](skills/blender-modeling/references/modeling.md), and [materials](skills/blender-modeling/references/materials.md)
- [Characters](skills/blender-modeling/references/characters.md), [terrain](skills/blender-modeling/references/terrain.md), and [fluids and effects](skills/blender-modeling/references/fluids-fx.md)
- [Visual review and silhouette comparisons](skills/blender-modeling/references/visual-review.md) and [blind A/B testing](skills/blender-modeling/references/independent-review.md)
- [Game assets](skills/blender-modeling/references/game-pipeline.md), including levels of detail and import checks in the target engine

Read [SKILL.md](skills/blender-modeling/SKILL.md) for the full workflow. If your agent cannot start independent review sessions, use the visual review guide to compare the renders against your references.
