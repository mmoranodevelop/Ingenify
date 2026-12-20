# Task-led interface design

## Establish the decision

- Review. Identify the task, visible behavior and cost of a failure. Cite the screen, state and evidence. Rank findings by task impact. Give one corrective action and a way to retest it. Label uncertain causes. Do not invent a score or pad the list.
- Redesign. Preserve learned navigation, domain terms and recognizable assets. Record the current task path and the friction being removed. Compare old and new with the same data and viewport.
- Create. Identify the audience, decision, usage environment and evidence. Separate unmet need from execution difficulty. State what observation would invalidate the approach, such as a buyer mistaking a pending hold for a booking. A mock walkthrough does not establish user demand.

Choose one coherent direction per project. Record how two decisions, such as grid density and control placement, follow from the user's job and content. Respect an existing system and explicit constraints. Compare alternatives only on request, using the same acceptance task.

## Structure Spec

Fill this in before rendering. Use explicit assumptions for missing information and protect customer data.

| Section | Required detail |
|---|---|
| Task | Actor, context, entry point, primary decision, success event, interruption, recovery, evidence and disconfirming observation |
| Information architecture | Route map, visible hierarchy, scan order, DOM order, focus order, persistent navigation, back behavior and scroll restoration |
| Direction | Brand references, two justified decisions, type roles, image treatment, alignment axes, material and density |
| Frames | Viewport, DPR, safe areas, scroll owner, gutters, spans, min/max widths, named landmark rectangles, breakpoints and reasons |
| Components | Slots, native element, accessible name, controlled values, state owner, optional fields, keyboard actions, focus return and failure boundary |
| Content | Locale, text budget, units, number formatting, source freshness, permitted truncation, full-value access and missing media |
| Tokens | Primitive → semantic alias → component property, theme overrides, forced colors and weakest measured contrast |
| Motion | Trigger, timeline, identity, interruption, announcement and reduced alternative from motion.md |
| Handoff | Isolated prototype, test fixtures, approved target geometry, screenshots, differences and outstanding checks |

## Choose the layout from the task

A phone booking screen keeps the selected time, total and commitment close. After a conflict preserve every still-valid field and focus the next choice. A dispatch table preserves the selected row when data refreshes, aligns units and offers keyboard shortcuts with visible equivalents. A storefront gives the actual stock, material and purchase conditions enough space to guide a decision. A publication can use an asymmetric opening when the headline and media support it.

Match navigation to platform conventions, reading direction and repeated actions. Order destinations by task frequency and urgency. Keep a predictable place for recovery. Use native controls when available. Choose one primary action per decision, with secondary actions visually distinct. A list can repeat a row action. For destructive confirmations identify the object, impact and safe exit. Do not rely on color, an icon, a tooltip or an animation alone.

## Stateful prototype and component tests

Use one state model for the selected item, filters, availability, pending request and result. Model transitions with explicit conditions. Derive visible content, enabled controls, accessible names and live messages from the same state. Block duplicate submissions. Distinguish a definite rejection from an unknown server outcome. Reconcile the latter before a retry. Keep demo writes local. Separate the prototype from production imports.

Use nested auto layout or intrinsic CSS tracks. Map text, booleans and interchangeable slots to component properties. Remove optional controls and images and verify reflow. Define wrapping, truncation, line limits, baseline alignment and focus visibility. Reserve predictable space for slow media. Test at 390 and 1440 CSS px, add 768 for complex reflow and inspect both sides of content breakpoints. Adapt to the supported device range and label exceptions.

| State | Fixture and interaction | Expected result |
|---|---|---|
| Ideal | A complete single record | The task works by keyboard, touch and pointer |
| Empty | No records or a filter with no match | Distinguish initial setup from clearing a filter. Retain the query |
| Loading | Delayed response, repeated activation | Stable dimensions, immediate text status and one pending operation |
| Error | Field rejection, denied permission, offline, conflict | Preserve valid data, report the cause where known and offer a viable next step |
| Overflow | One and 500 rows, three-line title, long locale, nine-digit amount | Numeric alignment, accessible full value, no unintended horizontal scrolling or obscured focus |

Check hover, focus-visible, pressed, disabled and selected variants where applicable. Test at 200% text size, with a fallback font, missing media, both supported themes and reduced motion. Verify the real tab sequence and focus after list updates, dialogs, cancellation and retry. A screenshot cannot demonstrate these behaviors.

## Handoff and review

Use editorial.md for the visual pass and measurement.md for browser evidence. Report observed, failed or untested per check. Include the expected state, actual result, frame, difference, impact and proposed fix. Compare type, imagery and rhythm visually even when geometry matches. Keep product confirmation, design review and production verification separate.
