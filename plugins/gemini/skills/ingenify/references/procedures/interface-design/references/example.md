# Worked handoff · reserve a bakery box

These are proposed targets for a fictional screen. Capture real browser measurements separately.

## Structure Spec

A walker has a phone in one hand and wants to reserve the remaining bakery box before closing. The completion event is a confirmed reservation id. Show pickup window, quantity, total and the reservation control in that order. Use the bakery's ink stamp as the visual anchor. The total stays explicit in the control. Keep the provider's source time near the availability label.

## Responsive frames

Start at scroll zero, DPR 1, Italian locale and 100% zoom. Use the same sample bakery, photo crop and quantity for both frames.

| Landmark | 390 × 844 | 1366 × 920 |
|---|---|---|
| Header | 18, 0, 354, 64 | 93, 0, 1180, 80 |
| Photo | 18, 80, 354, 236 | 93, 112, 680, 454 |
| Purchase summary | 18, 340, 354, 232 | 793, 112, 480, 232 |
| Reserve button | 34, 500, 322, 56 | 817, 272, 432, 56 |

At wide widths the image spans seven tracks and the summary spans five with a 20 px gutter. At narrow widths both use the same inset. Collapse when either side falls below its minimum readable width. Keep the primary action after the total in the tab order. With long content allow the summary to grow and push the button down. Use a separate fixture for that condition.

## Tokens and variants

Use paper #fffdf6 and ink #20251b. Body 1rem/1.5, heading 2rem/1.125 at weight 650, price 1.5rem/1.25 with tabular figures. Align label and currency baselines. Pin the photo focal point to 48% 55% and preserve the frame if unavailable. Use a 16 px outer corner and an 8 px inner corner separated by 8 px.

| State | Visible feedback | Focus and action |
|---|---|---|
| Available | Prenota per 5,00 € | Submit once by touch, Space or Enter. |
| Pending | Prenotazione in corso | Keep focus. Guard duplicate requests. Announce status. |
| Confirmed | Prenotazione confermata and pickup window | Focus reservation heading on navigation. |
| Sold out | Ultima confezione già prenotata | Offer return to nearby bakeries. |
| Unknown outcome | Verifica la prenotazione | Reconcile server state before another write. |

## Motion and comparison

On confirmed response draw the bakery stamp stroke in 220 ms with cubic-bezier(.2,.8,.2,1) from the stamp center. Keep the confirmation text immediate. Interrupt on route change. With reduced motion display the complete stamp immediately. Compare screenshots after font load and settled animation. Target 1 CSS px maximum landmark deviation for the fixed fixture. Inspect the longest bakery name, keyboard focus, 200% zoom, network failure and a raced last item separately. See measurement.md for the runner contract.
