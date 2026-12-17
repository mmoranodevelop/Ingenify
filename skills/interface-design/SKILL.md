---
metadata: {internal: "true"}
name: interface-design
description: "Specify information architecture, responsive layout, visual tokens and motion. Verify the prototype against rendered geometry and accessible states."
---

# Interface design

Read references/ui-rules.md for the Structure Spec and preserve the customer's recognizable elements. Use references/art-direction.md for composition, typography and visual hierarchy. Follow references/motion.md for temporal behavior. Read references/example.md for a measured handoff.

1. Diagnose the costliest usability failure and define one observable completion event. Annotate existing hierarchy before adjusting color or type. Choose one direction based on the content and platform.
2. Write design/structure.md first. Include the frame table, reading sequence, component anatomy, content limits, interaction states and motion score. Define semantic and component tokens in design/tokens.css. Keep an interactive design/mockup.html outside production imports. Scope all three under a named design subdirectory when preserving a prior baseline.
3. For each primary state, build narrow and wide frames from realistic content. Include loading, zero results, long strings, pending, failure, retry and success. Test the task by keyboard. Inspect focus after updates, zoom, contrast on composited surfaces, touch targets, font fallback and reduced motion.
4. Save the prototype geometry before implementation. Apply references/measurement.md to bind the visual contract to CI and compare the shipped component using the same fixtures, viewport and browser. Mark missing checks explicitly. Never infer frame rate from a still.
5. Report journey, accessibility, states, audit_passed and the three files in inputs. Record measured differences, alignment decisions and unresolved tradeoffs. A review-only request receives findings and a corrective spec without writes.
