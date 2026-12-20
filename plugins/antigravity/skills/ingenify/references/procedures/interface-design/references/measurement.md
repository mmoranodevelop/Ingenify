# Browser measurement contract

Freeze the target geometry in the CI report before running the integrated UI. Include prototype files in inputs. Use required_cases for rendered states and case_artifacts for their screenshots. Declare a visual_frames object keyed by those same case names. Each entry contains viewport [width,height], boxes mapping landmark IDs to [x,y,width,height] in CSS px, and tolerance in CSS px from 0 to 4. Every UI test needs at least two widths. Use 390 and 1440 CSS px by default and add 768 for complex layouts. Document product-specific sizes. Require one reduced-motion check per frame.

```json
{
  "required_cases":["picker-small","picker-wide"],
  "case_artifacts":{"picker-small":".ingenify/qa/s.png","picker-wide":".ingenify/qa/w.png"},
  "visual_frames":{
    "picker-small":{"viewport":[390,844],"boxes":{"panel":[16,24,358,360]},"tolerance":1},
    "picker-wide":{"viewport":[1366,920],"boxes":{"panel":[343,48,680,360]},"tolerance":1}
  }
}
```

Read device-independent viewport dimensions using innerWidth and innerHeight. Wait for document.fonts.ready, image decoding and settled transitions. Write fresh captures during the verification command, preferably in a run-specific .ingenify/qa/ directory. Reusing an unchanged file from an earlier run fails. Capture the visible viewport as PNG with device scale factor 1. Keep high-density or full-page images as separate artifacts. The runtime checks PNG dimensions, chunk integrity and the artifact digest. Measure visible landmarks with getBoundingClientRect(). Use stable IDs. Do not round. Repeat the interaction under reduced motion. Assert no unintended horizontal scrolling, verify the focus target and confirm motion is suppressed before reporting success.

Emit visual_frames in the command's last JSON alongside executed, failed, cases and artifacts. Each result contains the measured viewport and boxes, overflow_px as a number, reduced_motion_checked and keyboard_checked as booleans. Return actual measurements independently of targets. The runtime compares every coordinate to the predeclared tolerance. It cannot certify pixel similarity, motion quality or truthful reporting. Keep the prototype and production renders separate. Compare same-size captures with an overlay and describe type, rasterization, contrast and content differences. Review any masks explicitly. Reject layout drift before changing a baseline.
