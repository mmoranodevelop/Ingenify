# Worked example

The branch diff adds `src/http/reservations.ts`. The new function reserves a box. Above the compare-and-set, a comment says "Check portions and then save the reservation". A wrapper `ReservationService` has one method, and that method only calls `reserve`. Nothing else calls the wrapper. A try/catch around the database call logs the error and returns null. The other handlers in `src/http/` let the error propagate.

Plain code deletes the narrating comment, calls `reserve` from the route, and deletes `ReservationService`. It deletes the try/catch so the error propagates like the neighboring handlers. The compare-and-set stays. A comment that the update must match the observed `portions_left`, because two requests can pass the read, stays. That race is a non-obvious constraint the types do not show.

The summary names `src/http/reservations.ts` and says the behavior is unchanged.
