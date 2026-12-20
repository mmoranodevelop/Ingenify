# Art direction and spatial specification

## Composition before decoration

Start with the unstyled content in reading order. Circle the decision, the evidence needed for it and the recovery path. Choose a composition from the actual content. Check scan distance, reading order and continuity with the longest title, missing media and largest amount. If the user asks for alternatives, compare them under identical conditions.

Choose a visual grammar appropriate to the material. An inventory benefits from common baselines, tabular figures and aligned units. An event guide can use a compact schedule spine and artwork keyed to stable event IDs. A document benefits from a measure cap and navigable landmarks. Reuse an existing identity. For a new one specify typography, one graphic device, crop rules and a motion signature. Avoid interchangeable card grids and oversized intros on operational surfaces.

## Frame schedule

Record viewport W×H in CSS px, device scale factor, locale, font files and weights, zoom, reduced motion and initial scroll. Give each landmark an ID and a rectangle [x,y,width,height] relative to the viewport at scroll zero. Document source order, scroll owner, stacking context and sticky offsets. Identify the first item below the fold. Use min-content tests to locate breakpoints. Check just above and below each threshold.

For n tracks, available width A, inline inset m and gap g, track width is (A − 2m − (n−1)g)/n. A k-track span includes k−1 gaps. Distribute fractional pixels in the layout engine. Avoid separately rounding each column. Record a width cap, edge padding, safe-area inset, drawer width, fixed versus intrinsic heights and axis alignment. At 390 px, four tracks, 18 px margins and 10 px gutters yield 81 px tracks. At 1366 px, a centered 1180 px content box with 12 tracks and 20 px gutters yields 80 px tracks.

Use auto layout in the design file. Specify hug/fill/fixed, wrapping, min/max sizes and baseline alignment for every component slot. In CSS translate to intrinsic tracks, minmax(0,1fr), min-inline-size:0 and overflow-wrap where necessary. Reflow controls in DOM order. At 320 CSS px, test for clipped content, nested scrolling, hidden actions and focus obscured by sticky regions. Reserve image aspect ratio before load and annotate the focal point.

## Type and color

For each role specify family and fallback metrics, optical size, weight, font size/line height, letter spacing, line limit, alignment and numeral style. Derive a compact type ramp from a body size and a ratio, then optically correct display sizes. Mix rem and viewport units inside clamp. Verify 200% text resizing. Measure actual wrapping with loaded fonts and again with fallback. Compare cap heights across adjacent controls. Use tabular-nums for changing totals and explicit currency, unit, reference, timezone and missing-value text.

Separate raw palette, semantic roles and component aliases. Define foreground/background pairs in light, dark and forced colors. Record contrast for the weakest pixel behind glyphs after compositing, including gradient extremes. Target WCAG 2.2 AA ratios of 4.5:1 for normal text and 3:1 for large text and required non-text indicators subject to applicable exceptions. Prefer 44 CSS px touch targets. Check the AA minimum of 24×24 CSS px or a documented exception, including spacing. Preserve textual state when color disappears.

## Component and data contracts

Name each component's slots, semantic element, accessible name, controlled value, state owner, hit area, focus destination and empty fallback. Distinguish stale, provisional, unavailable and zero. Put units near values and source freshness near the decision. For imported data preview the exact projection, dropped columns, row count and audience before committing. Show an actionable validation error with record and field. Keep raw values out of analytics and error logs.

For handoff include the decision table, component variants, tokens, narrow and wide prototype captures, motion score, accessibility notes and discrepancies. Record a redesign as a task-level before/after comparison. A better aesthetic score alone cannot demonstrate improved task success.

## Token handoff example

Use project names and actual brand inputs. In a design tool use collections for primitives, semantic roles and component properties. Restrict each token to valid use sites. In CSS carry the references through, including spacing, borders and focus. This illustrative chain covers the reserve control.

```css
:root {
  --ink-900: #102a36;
  --paper-0: #fff;
  --action-fill: var(--ink-900);
  --action-text: var(--paper-0);
  --reserve-bg: var(--action-fill);
  --reserve-label: var(--action-text);
}
[data-theme="dark"] {
  --action-fill: var(--paper-0);
  --action-text: var(--ink-900);
}
.reserve { background: var(--reserve-bg); color: var(--reserve-label); }
```

Set theme attributes on the root in this example. For nested themes redeclare dependent aliases at the same scope. In the browser inspect computed values on the actual control in each state and mode. Temporarily change one primitive in the prototype, confirm only its mapped roles respond, then restore it. Check for unresolved custom properties, circular references, wrong variable scope and hard-coded component overrides. Retain the component name, semantic role, primitive, CSS property, computed value and any measured contrast issue in the handoff.

## Rhythm, identity and platform

Start with the existing spacing scale. For a new web surface test a 4 or 8 px rhythm, with more space between groups than inside them. Tune concentric corners by subtracting the inset from the outer radius. Align optical baselines and icon stroke weights across sibling controls. Start continuous prose near 16 CSS px, 1.4–1.6 line height and 45–75 characters per line. Adapt to the script, reading distance and font metrics. Keep captions legible under zoom.

Preserve recognizable assets, crop, color roles and language across receipts, errors, empty states and embedded controls. Use explicit text and icons for success, warnings and errors when the brand accent conflicts with status colors. Place frequent phone actions within thumb reach, check both orientations and account for the software keyboard. On desktop keep list context beside detail when space permits. On a kiosk check viewing distance and reachable controls. Use logical start/end placement for bidirectional content.
