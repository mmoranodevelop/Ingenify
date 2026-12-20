# Editing examples

**Italian UI.** “Purtroppo si è verificato un problema. Ci scusiamo per l’inconveniente.” If the server returned a slot conflict, write “Orario appena prenotato. Scegli un altro orario.” For a timeout with unknown commit status, offer a status check before a retry.

**English review.** “Overall, this elegant change could benefit from more robust tests. Hope this helps!” With evidence of a race in the update, write “Two requests can read the last slot before either writes. Add a concurrent test that expects one success and one conflict.”

**Keep unchanged.** “Do not remove `--dry-run` until the preview matches the expected target.” Its negation is operationally necessary.

**Unsupported claim.** If the only source measures response time, it cannot support a claim about increased sales. Report the mismatch. Never substitute a plausible conversion rate.
