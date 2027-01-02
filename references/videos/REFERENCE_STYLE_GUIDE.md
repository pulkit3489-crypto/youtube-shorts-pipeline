# Reference video direction — mandatory creative source

These are the eight owner-supplied reference videos stored in `references/videos/`:

- `1.mp4`
- `2.mp4`
- `3.mp4`
- `4.mp4`
- `5.mp4`
- `6.mp4`
- `7.mp4`
- `8.mp4`

They are creative references for the *kind* of short to make, not footage to copy or reuse. Do not reproduce their exact scripts, dialogue, characters, shot sequences, branding, or unique compositions. Invent original topics and scenes while following the common visual/storytelling grammar below.

## Shared visual grammar

Use the supplied videos as the owner's reference set when they are available for direct inspection. Do not assume every reference uses the same genre, pacing, or visual technique. Extract only transferable principles: a legible hook, clear visual stakes, purposeful escalation, camera changes that reveal information, coherent lighting, spatial depth, readable captions and a satisfying payoff. Do not claim a clip was inspected unless its actual frames/audio were decoded and reviewed in the current workflow.

- Compose for vertical 9:16 short-form viewing; keep the central event readable on a phone.
- Establish one clear focal event, object, mechanism, location or visual contradiction immediately.
- Build stylized cinematic environments with spatial depth, layered foreground/midground/background, perspective and motivated lighting. Use the approved illustrated/animated 2.5D/3D art direction rather than flat slides.
- Vary palette and environment to fit each original story; do not reuse one generic background.
- Use wide views to establish scale, close-ups to prove details, and POV/over-shoulder views to place the viewer inside a situation. Do not repeat one angle mechanically.
- Make the visual sequence tell the story: show the event, consequence, clue/mechanism and payoff through specific physical actions.
- Use short, high-contrast captions in the lower safe area. Keep the subject and action unobstructed; preserve the existing caption renderer and timing system.
- Each shot must add new information, escalation, reaction or reveal.

## Script-writing rules

- Write as a short story, not a lesson, list of facts, or lecture. Start with an unusual event, surprising outcome, conflict or unanswered visual question.
- Establish a relatable stake and concrete situation quickly. Escalate through actions, failed attempts, consequences, discoveries and a satisfying reveal.
- If the topic involves physics or another real-world principle, embed the principle naturally in what happens. Do not open with a textbook definition or enumerate rules. Explain only what the story needs, in simple language, after the viewer has seen the effect.
- Keep claims accurate. Never invent scientific facts to force a dramatic ending.
- Build every narration beat around something that can be shown on screen. Avoid abstract lines with no visible action, prop, reaction or environmental consequence.
- End on a memorable visual or emotional payoff. Never copy a reference video's hook, plot, wording or ending.

## Asset-generation rules

- For every narrated beat, specify the exact visible subject, prop, action, environment, camera framing and lighting.
- Build real depth: foreground occluders, active midground action, far-background landmarks and atmospheric separation. Where source assets allow, use 3–6 independent depth planes with alpha transparency and distinct Z positions.
- Keep the main action unobstructed and inside the 9:16 safe frame. Make the hero object large enough to read on a phone.
- Use motivated camera movement (macro/close push-in, tracking, pan, pull-back, POV or scale-revealing wide shot) only when it clarifies the story beat.
- Animate only motivated elements. Specify what moves, why, direction, duration and settling behaviour; avoid random perpetual motion.
- Maintain Kiggy's approved master identity and outfit exactly. Vary pose, expression, framing, lighting and environment—not identity.
- Do not use reference MP4s as episode backgrounds, textures or final-video inserts. They are for creative analysis only.

## Mandatory usage and honest limitations

- The script generator and scene asset planner must load this guide for every episode, for both Physics and Weird Rules tracks.
- Keep all eight MP4 paths in sync with `manifest.json`, the asset planner and the GitHub Actions LFS hydration check.
- The scene asset planner may list the available reference paths in its plan, but listing paths is not proof of visual analysis. Any workflow that claims to analyze a reference must first decode and inspect its actual frames (and audio if making audio claims).
- If any MP4 LFS object is unavailable or remains an LFS pointer, log a clear warning and still apply this guide. Never silently pretend the videos were inspected.
- Treat the eight videos as creative references only; create original stories and shots rather than copying footage, dialogue, characters, branding or exact compositions.

This guide describes how to use the owner's reference set; it does not claim that all eight clips share identical technical metadata or style.
