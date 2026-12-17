# Worked example

Fictional fork. How a reservation records that the box was picked up. Setup has two seats, both `host` and `host-default`, agents `maker` and `reviewer`. Design contest reads that file and launches two agents, not three.

Seat 1 writes option A. Two booleans, `is_open` and `is_picked_up`. The data shape allows both true. The caller must keep them in sync. It fails by showing a box as reserved and collected.

Seat 2 writes option B. One field, `state`, with `open`, `picked_up`, or `missed`. The data shape cannot be both open and picked up. The caller reads one field.

Chosen: B, from seat 2. Rejected: A. The caller learns one field, and the illegal pair cannot be stored. `.ingenify/seats.json` marks both seats `done`.
