# Worked example

The HTTP layer emits the success result before the storage operation checks capacity. Move the decision into the single atomic claim.
