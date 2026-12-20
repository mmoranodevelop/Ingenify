# Motion choreography and compositing

## Motion score

For every transition name the trigger, semantic state change, element identity, pivot, from/to values, delay, duration, easing, interruption, focus behavior and reduced variant. Define the entry, steady state, exit and cancelled frame. Give status changes a text or live-region equivalent immediately. Preserve the final state if animation is unavailable. Use no choreography for repeated typing, sorting or high-frequency navigation unless it improves tracking.

Candidate timings below are design starting points in milliseconds. Measure on the target device.

| Interaction | Track | Timing and origin | Cancellation / reduced |
|---|---|---|---|
| Press | scale 1 → .98 → 1 | 80 down, 120 up, center | Reverse on pointercancel. Retain outline only. |
| Disclosure | translateY 6px → 0, opacity .4 → 1 | 180, cubic-bezier(.2,.8,.2,1), anchored edge | Reverse from computed progress. Show content immediately. |
| Selected marker | translate between measured bounds | 220, cubic-bezier(.65,0,.35,1) | Retarget from current transform. Snap marker. |
| Modal | Backdrop alpha 0 → .32, panel translateY 12px → 0 | 140 and 210 concurrently | Escape cancels, restore trigger focus. No travel in reduced mode. |
| Success | Path stroke-dashoffset from path length to 0 | 240 after committed write | Replace with static check and status. Never delay a retry. |

## Spatial continuity

Match by stable record ID. In FLIP measure first and last boxes in the same coordinate system, batch reads and writes, apply inverse delta, play to identity. Keep text on an unscaled child. Skip zero-sized or recycled elements. For same-document View Transitions assign unique names only to participants and commit the DOM once via the update callback. Fallback to the same update without snapshots. Cancel on rapid input, preserve focus and avoid carrying sensitive content across an authorization boundary.

For a spring specify mass, stiffness, damping, initial velocity and settling tolerances. Damping ratio equals c/(2√(km)). Start near critical damping for controls. Limit overshoot within the clipping envelope. Never animate numerical truth through invented intermediate values. Do not mix springs and fixed-duration promises without measuring settling time.

## Material and advanced effects

- Establish one light vector and depth order. Separate a tight contact shadow from a softer ambient lobe. Use elevation to explain overlap or affordance. A focus ring is separate from the shadow.
- For translucent surfaces specify backdrop, tint alpha, bounded blur region, opaque fallback and the worst-case contrast pair. Test forced colors, high contrast, missing backdrop-filter and reduced transparency where available. Do not animate a full-screen blur.
- For masks and gradient reveals annotate clip bounds and final fallback. Keep controls, live text and focus rings outside the clipped subtree. Pin decorative SVG to a viewBox and reserve intrinsic dimensions. Limit parallax to nonessential artwork and provide a still. Disable tilt for coarse pointers.
- For canvas or WebGL define pixel-ratio cap, memory budget, context-loss fallback, visibility pause and a semantic DOM equivalent. Reject effects without a specific hierarchy or feedback role.

## Instrumentation

Use transform and opacity where possible. Confirm compositing with performance traces and paint flashing. Check layer memory, layout invalidation and long tasks. Remove temporary will-change after playback. Record median and slow frames against 16.67 ms at 60 Hz or 8.33 ms at 120 Hz. Label emulation, hardware and sampling window. A duration is not a frame-time measurement.

Inspect 0%, mid-transition and settled states. Test double activation, reverse, tab, Escape, resize, background/foreground and source updates mid-transition. With prefers-reduced-motion: reduce, omit nonessential travel, scaling, blinking, parallax and smooth scrolling. React to preference changes for running Web Animations. Record focus and final content in both modes. Keep visible pause controls where required.

On theme, selection and error changes, sample the actual foreground and composited background together. Check the first painted frame, intermediate keyframes and both endpoints in each direction. A dark label can appear against the old dark fill while only the fill interpolates. Switch the pair atomically when the transition loses contrast. Use a short press transform for tactile feedback if appropriate, with no displacement in reduced motion. For a repeatable browser test inspect getAnimations(), pause the relevant effect and seek its currentTime before reading computed styles. Waiting until the transition ends can conceal the failure.
