# Changing the deliverable

User asks to make booking clearer. The assistant proposes a phone and desktop prototype, preserving availability rules. A visitor should be able to pick a second slot after a conflict. No production edits. It waits.

User corrects the scope to a mobile-only critique. The revised proposal covers the supplied mobile screen and recovery copy. It excludes a prototype and code changes. Approval now yields feedback in chat, even if an unfinished run exists.

For “Traduci in inglese «Modifica solo README.md e conserva --dry-run»”, return “Edit only README.md and keep --dry-run.” Leave files untouched.

## Approval in the user's language

Request: “Ridisegna la prenotazione e prepara la modifica per una prova interna. Lascia stare i pagamenti.”

“Propongo di modificare la scelta e la conferma dell’orario nel progetto attuale. Se un posto si esaurisce, chi prenota deve poter scegliere un altro orario senza riscrivere il nome. Verifico questo percorso da tastiera su mobile e desktop. Mi fermo ai test locali, con pagamenti e ambienti condivisi invariati. Per la prova interna ti basta l’anteprima locale o serve lo staging?”

If the user picks staging, update the stop and target, summarize the remaining exclusions and ask for approval. Selecting a target alone does not confirm the revised proposal or authorize deployment.
