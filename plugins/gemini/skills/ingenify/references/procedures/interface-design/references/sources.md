# Design research · 17 December 2026

These public sources informed the design method. The measurements, CSS values and test contracts are Ingenify recommendations. The selection covers complementary disciplines and makes no ranking claim.

| Practitioner and source | Transfer to a product review |
|---|---|
| Dieter Rams · [Design Museum](https://designmuseum.org/discover-design/all-stories/what-is-good-design-a-quick-look-at-dieter-rams-ten-principles) | Make the product understandable. Remove cues that falsely suggest capabilities. |
| Jakob Nielsen · [usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/) | Show system status, prevent avoidable errors and provide an exit and a recovery path. |
| Giorgia Lupi · [Data Humanism](https://giorgialupi.com/data-humanism-my-manifesto-for-a-new-data-world) | Expose the context of a number, including provenance and limits of observation. |
| Tim Brown · [modular typography](https://alistapart.com/article/more-meaningful-typography/) | Derive related sizes from meaningful anchors. Validate the line breaks optically. |
| Ethan Marcotte · [responsive web design](https://alistapart.com/article/responsive-web-design/) | Derive reflow from content, flexible grids and media. Document where the composition changes. |
| Brad Frost · [Atomic Design](https://atomicdesign.bradfrost.com/chapter-2/) | Check primitive tokens in a complete component and the component in a page with variable content. |
| Josh W. Comeau · [shadow composition](https://www.joshwcomeau.com/css/designing-shadows/) | Tie layered shadows and ambient tint to relative elevation. |
| Emil Kowalski · [animation craft](https://emilkowal.ski/ui/good-vs-great-animations) | Choose easing and origin for the gesture and distance. Evaluate interruption and repetition. |
| Val Head · [motion sensitivity](https://alistapart.com/article/designing-safer-web-animation-for-motion-sensitivity/) | Protect users from nonessential spatial motion while retaining feedback. |

## Technical references

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) inform accessibility checks. [Animation from interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) is AAA. Ingenify recommends a reduced variant even for AA work.
- [Browser animation performance](https://web.dev/articles/animations-guide) informs paint and composition checks. [Same-document transitions](https://developer.chrome.com/docs/web-platform/view-transitions/same-document) inform the progressive enhancement path.
