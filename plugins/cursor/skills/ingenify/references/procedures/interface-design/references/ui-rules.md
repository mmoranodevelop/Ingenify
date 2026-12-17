# UI rules

Use these rules as project heuristics. Record platform requirements, accessibility criteria and local design decisions separately. Consult art-direction.md, motion.md and measurement.md for production constraints. See sources.md for design research and technical standards.

Use the file in three modes.

- Review. Number the issues, name the rule, and show a fix.
- Redesign. Inventory the existing content and interactions. Document the problem each change solves, then test component variants and responsive layouts in an interactive prototype.
- Create. Fill the Structure Spec before any pixel or markup.

Most weak screens are disordered, not merely unstyled. Order the information, apply a skin that belongs to this brand, then add a purposeful signature detail.

## Structure Spec

Fill every line before drawing. If you cannot fill a line, write the assumption and label it as an assumption.

1. User and context. Who they are, where they are, and what state they are in.
2. Top task. The single reason most people open this screen.
3. Motive. Aesthetics, strategy, or usability. Pick one primary motive and name its metric.
4. One primary action for this screen. Exactly one.
5. Navigation items ordered by how often people use them. Not by the org chart, and not by what the company wants to push.
6. Brand inputs. Palette, type, motif, and tone. Say whether the design is meant to stay neutral or to show character. That choice belongs in the brief.
7. The optional signature detail, plus two or three elements only this brand owns.

## Order

One thing lives in one place. Merge a duplicated search, a page that repeats home, a price shown twice, and a footer that repeats the whole navigation.

A menu with more than about nine items gets cut or grouped under titles. Show only the options that fit the current mode.

Daily tasks sit high and large. Rare items such as legal, language, and careers move to the profile, the footer, or More.

A screen with no distinct job gets absorbed into the screen that already does that job. A short task with a long path is a defect.

An app tab bar has three to five items. It stays on the main sections. It leaves on a detail page, which gets a back control instead. The center item is the most used action, not a campaign.

A native app does not use a hamburger for primary navigation. Secondary tools live in Profile or More. A mobile website may use a menu, and that menu holds navigation only. Cart, book, and call stay outside it.

Logo at the left, and it links home. Navigation or search in the center. Profile, account, and cart at the right. Back at the left with an arrow. Continue at the right. The primary button keeps the same place on every step.

Home shows what matters now, then themed discovery. It is not a flat catalogue of everything.

Search is a text field first and filters after. Enter submits. Keep the magnifier and drop a separate Search button. When search is the product, it stays available. On a small site, a need for search means the navigation failed.

Screens open at the top. Language and accessibility stay reachable and show their current value.

## Hierarchy

Two items do not share the same weight. One filled button in a section. The alternatives are an outline button, a ghost button, or a link.

The datum the user came for is the largest text. Price, total, dose, time, or status stays visible without a drill-in. Put the price inside the buy control. Put a recap at the top of a receipt.

People scan. Make the item recognizable without a paragraph, and give one item the emphasis that stops the eye.

Different content types get different shapes. Do not rely on a label alone when the shape can carry the difference.

Use the user's words. No internal codes in the interface. A control name states the outcome. Warnings are short.

A number says whether it is good or bad, and against which reference. Add a status treatment and say what is decisive. A dot is not a count.

Delete decoration that says nothing. That includes a connector line with no meaning, an eyebrow that repeats the title, a welcome line, and a counter nobody uses.

## Components

A component looks like what it does. A carousel shows pages and a cut-off next item. On and off is a switch. A clickable card is clickable as a whole, without a second Details button that goes to the same place. A button that opens a menu has a chevron. An external link has an icon.

Use elevation for overlap or interactive affordance. Establish a single light source and a small set of elevation tokens.

Show state. Loading, sent, success, error, active, recording, and selected must be visible. Feedback must not look like a failure.

Put a control next to the thing it changes. A confirmation opens next to its trigger. An error sits under the field, not in a banner at the top of the form.

One element has one meaning. One gesture does not do two jobs. Two controls do not lead to the same place. Identical buttons do not behave differently. The same behavior looks the same everywhere. An arrow points the way the thing opens.

Intuitive means a person succeeds on the first try without a lesson. If a control needs a tooltip to be understood, redesign the control. Expert options sit behind a secondary gesture.

Edit in place. Always offer a way back to the default.

A badge counts the thing it sits on. Read or expired notices clear themselves.

A confirmation shows the object, image and name, at the top. Buttons state the real effect. A destructive action is red and secondary. It is not a red primary button.

Limits show up on the control. A stepper stops at its maximum. An unavailable option stays visible, disabled, with the reason. Do not hide it.

## Visual system

Use one radius scale, one border, one shadow, one button family, and one icon set.

Prefer one continuous corner family. Nested corners are concentric. The inner radius is the outer radius minus the padding. Use pills for search, tabs, chips, and filters. Do not introduce a single square corner into a curved system. A motif repeats on purpose or it does not appear.

Use familiar icons. One stroke for the whole set. Icons sit to the left of labels. Either the icon speaks alone, or the icon and the label are always visible. Do not show the label only on the active item. Remove an icon that repeats what the color or the text already says.

Define color roles before hues. The roles are primary action, secondary, disabled, success, warning, error, and surfaces. One filled accent on a screen. It marks the primary action or the single item that must stand out. The brand color is not decoration. Red is for errors, destructive actions, live status, and numeric badges. When the brand itself is red, the primary action is neutral or black. A serious warning is not styled as a casual tip. Category color may code data. Strong color comes from the content, not from the chrome. Themes keep the same roles and the same contrast.

Measure contrast. Do not eyeball it. Use the WCAG criteria in art-direction.md. Report the ratio you measured. Text on a photo or on glass gets a scrim, a gradient, or a blur that you can read. Glass sits on media, with one light direction. Glass on a large flat color is noise.

Use the platform or brand font. The page title is large. Section headings are medium. Metadata is small and quiet. The key datum is the largest. Left-align. Center only a poster moment. Standard. Body text is at least 16px on the web, line length stays about 45 to 75 characters, and body line height stays about 1.4 to 1.6.

Gaps between groups are clearly larger than gaps inside a group. Text does not touch an edge or an image. Use the width you have. A desktop layout is not a stretched phone layout, and a phone layout is not a desktop layout stacked by accident. Standard. Space on a 4 or 8 pixel scale. Side by side buttons share a height.

Starter roles, Standard, to replace with brand values.

```css
:root {
  --r-xs: 6px;
  --r-sm: 10px;
  --r-md: 14px;
  --r-lg: 22px;
  --r-pill: 999px;
  --c-bg: #fafafa;
  --c-surface: #ffffff;
  --c-fg: #111111;
  --c-muted: #5f6368;
  --c-primary: #0b57d0;
  --c-error: #d93025;
  --c-ok: #188038;
  --c-warn: #b45309;
  --border: 1px solid color-mix(in srgb, var(--c-fg) 10%, transparent);
  --shadow-interactive: 0 1px 2px rgb(0 0 0 / 6%), 0 6px 20px rgb(0 0 0 / 8%);
}
```

The primary color is for the one action or the one highlight. Warning text uses a hue that still meets the contrast rule.

Connect each transition to a state change. Specify temporal behavior and fallback in the motion score.

## Brand and soul

Apply the whole brand. Palette, motif, and tone. A cheerful brand with a sad product UI is a failed redesign.

Do not impose a personal style. A redesign stays in the client's language and in the platform language. Keep their light or dark choice.

Find two or three elements only this brand owns. A shape, a crop, a movement. Do not give every client the same white page, the same neutral face, and a huge title. Do not clone the category leader.

Change a visual language only for a stated reason, and keep one or two recognition anchors. A new page inside an existing product stays in that identity.

A logo is not a system. Deliver placements, the icon set, radii, color rules, type, and two or three microcopy samples for error, success, and empty.

A recurring shape needs a functional or semantic reason. A trend belongs in a replaceable part, not in the mark.

Carry the system to the forgotten surfaces. Empty, error, missing page, email, checkout, legal, consent, and embedded widgets.

Give a meaningful transition a recognizable brand detail when it aids the task. Omit flourish from urgent or repetitive flows.

Prefer a control that looks like a control. Use a grid on service screens. One off-grid moment is allowed where you tell the story.

## Platforms

On a phone, frequent actions sit in thumb reach. Filters can use a bottom sheet. A floating tab bar is acceptable when it stays readable over the content.

On a desktop, use the width. A sticky summary is allowed. A three-zone layout is navigation, content, and a service column.

Test the longest translation and both orientations.

On a kiosk, primary information sits where the eye and the hand both reach. Accessibility controls sit low enough to use.

Accessibility includes vision, motor, hearing, and reading. Icons beside labels help. Standard. Also provide a keyboard path, a visible focus, alternative text, and correct names for assistive tech.

## Commerce

The primary action stays visible. It does not live inside a menu. A cross-sell is an image, a price, and a way to add it, offered when the person can use it.

Promotions name the concrete offer. Pricing starts from the price and shows a few real differences. Excluded items stay visible and disabled.

Commercial slots stay honest. Do not disguise an ad as a feature, hide support, pre-tick consent, or hide the decline control. Hierarchy may steer a choice. Tricks may not.

Gamification needs a visible goal and a progress indicator. Onboarding does not ask for a code the person does not have.

## AI surfaces

Show listening, thinking, answering, and error as distinct states. A glow is not a state. Give the assistant a name, a mark, and a tone that fit the brand. An AI action has its own zone and does not share a control with an ordinary action.

## Blacklist

Remove these, or justify the exception against a rule above.

- A gradient hero, glow blobs, or floating orbs, with no brand content.
- A welcome line or a slogan that hides the top task.
- A fake statistic.
- Three equal cards with decorative icons.
- Two filled buttons with the same weight.
- A shadow on every block.
- Mixed radii with no scale.
- Accent color on many unrelated items.
- Unmeasured gray text, or text sitting directly on a photo.
- Glass on a flat background.
- A hamburger as the primary navigation of an app.
- The same neutral face for every brand.
- Placeholder copy, perfect stock photos, and titles of three generic words.
- Tooltips that explain ordinary controls.
- Scroll-triggered decoration.
- A desktop page that is only a stacked phone page.
- Icon-only navigation whose label appears only when active.
- A footer that repeats the whole navigation, or an eyebrow that repeats the title.

## Stress

Try a long title, a missing image, a phone photo, zero items, one item, a large count, the longest translation, dark mode, glare, the error state, the empty state, and the content the client will upload later. If the screen only works with perfect content, change the screen.

## Output

For a review, start with what works. Then the likely reason for each choice, or say the reason is unknown. Then three to seven issue groups. Each issue names the element, the rule, a measurement when you have one, and a fix. Mark personal taste as a personal note. End with a score out of 10 and a checklist.

For a redesign, write the motive and the metric, the Structure Spec, the structural moves, the brand application, one idea that answers the underlying job, and a purposeful signature detail. Every change has a reason.

For a new screen, write the objectives, the requirements, the constraints, a few directions including one absurd one, then one theme applied everywhere. Build tokens first, then components with default, hover, focus, pressed, disabled, loading, error, and empty, then the screens.

## Self-audit

Run this list before you deliver. Every line is pass or fail.

- Exactly one primary action on the screen, with no equal-weight pair.
- Nothing important is duplicated. The top menu is grouped and ordered by use.
- Back sits on the left with an arrow. The primary control keeps its place.
- The key datum is the largest text and does not require a drill-in.
- Labels use the user's words. Controls state the outcome.
- Contrast for quiet text and for text on images is measured and written down.
- Elevation, borders and radii map to defined tokens. Focus remains visible.

- One accent on the screen. Red stays on errors, destructive actions, live status, and count badges.
- Components show what they do, and they show their states.
- Controls sit near their targets. One element has one meaning.
- Space between groups is larger than space inside a group.
- The brand is applied, with two or three owned elements.
- Any signature detail has a purpose and a static alternative.
- Phone and desktop are both designed when both exist.
- The stress list has been tried.
- No blacklist item remains without a named rule that allows it.
