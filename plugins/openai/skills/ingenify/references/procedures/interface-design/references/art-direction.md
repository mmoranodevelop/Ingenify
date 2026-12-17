# Art direction and spatial specification

## Composition before decoration

Start with the unstyled content in reading order. Circle the decision, the evidence needed for it and the recovery path. Sketch two silhouettes at thumbnail size. Compare both using the same long title, missing media and largest amount. Choose by scan distance, reading order, continuity and the visible portion of the next task. Retain the reason for rejecting the second.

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
