# Ingenify

**Turn a customer problem into a tested first release.**

Use Ingenify in your AI assistant to test demand, scope an MVP, design a prototype or verify a change in an existing product. You choose the stopping point. Ingenify answers in your language and works with your existing infrastructure.

## Get started

With access to the repository, use `/plugin install ingenify --marketplace mmoranodevelop/Ingenify` in Claude Code. For a single session, run `claude --plugin-dir /path/to/Ingenify/plugins/claude` from your project. Try `/ingenify:ingenify` or `/ingenify:ingenify-scale`.

Open a new conversation and select **ingenify**. Try “I want to help bakeries sell leftover bread. Give me a one-week demand test.” For an existing codebase try “Find out why two customers can claim the last box. Investigate only.” Choose **ingenify-scale** to compare two approaches against agreed criteria.

## Requirements and control

Discovery and planning work in chat. Local verification needs Python 3.12+, a writable project and your build tools. Use the [operator guide](skills/ingenify/references/operations.md) for the CLI. Keep `.ingenify/` private. Review project commands before execution. Production requires explicit confirmation. No separate Ingenify account or backend is required.

See [privacy](PRIVACY.md) and [license](LICENSE). For support, use the [project issues](https://github.com/mmoranodevelop/Ingenify/issues) with a minimal, redacted reproduction when accessible.
