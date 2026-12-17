---
metadata: {internal: "true"}
name: test-first
description: "Exercise a new acceptance assertion before a bug fix or feature change."
---

# Test first

For bugs read the reproduction report first. For features use the accepted contract. Make the smallest observable check. Run it before a production edit. Record observed and expected, test location and a command that fails for the intended reason. A green check, setup error or unavailable runner cannot pass this gate. Preserve the test and require it to pass after integration.
