# Worked example

Fictional lanes from the leftover-box board.

Lane A, task T2, file list `src/http/boxes.ts`. The worker adds `POST /boxes` and rejects `portions_left` below 0.

Lane B, task T3, file list `src/http/reservations.ts`. The worker adds reserve with a compare-and-set on `portions_left`.

Neither worker edits `src/domain/box.ts`, because T1 already owns that file and is done. Neither worker adds a narrating comment, an extra abstraction, unused flexibility, or code the task did not ask for. The lead reads both diffs, runs the tests named in the test skill, and marks T2 and T3 done only after the HTTP checks pass.
