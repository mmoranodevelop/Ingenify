# Ingenify evaluation

## Catalog and quality regression checks · 1.3.0

The reference is the local `v1.2.0` tag. Ingenify 1.3.0 exposes 31 skills per native package, up from two. The two installers also register 31 portable names. Compare a trusted checkout of that tag with the current tree using `python3 -B tests/hosts/upgrade.py PATH_TO_1_2_0`. It creates temporary profiles and checks that another provider’s writing skill survives the upgrade and removal.

For the same change route, the old test accepted a passing command plus `visual_checked=true` without any frames. The new negative test rejects this case before executing a verification command. The new browser fixture freezes target rectangles separately from the page and tests the bundled runtime. Its three viewports cover selection, loading, conflict recovery, keyboard focus, a 500-row list, token propagation, zoom and reduced motion. A changed screenshot reopens the test. The [editorial pairs](../tests/scenarios/editorial.json) exercise literal preservation and deliberate changes for review. These are reproducible engineering checks. Assess tone, visual quality and semantic equivalence with a human reviewer.

## What the routing test measured · 16 December 2026

One ephemeral Codex CLI 0.147.0 session classified independent Italian and English prompts using the entry skill and routing instructions. Labels were fixed before scoring. The session saw the label vocabulary and prompts, with expected answers held back. This measures classification in a batch. It cannot predict completion rates, activation of the installed plugin or authorization behavior.

| Run | Correct | Notes |
|---|---:|---|
| Initial [22 cases](../tests/scenarios/routes.json) | 20 / 22 | Confused design comparison with evaluating an idea, and deployment on a VM with migration |
| After clarifying the rules | 21 / 22 | Corrected the design comparison. The VM case remained ambiguous |
| [Additional cases](../tests/scenarios/additional.json) in that second run | 12 / 12 | Included migration, release, split work and read-only requests |

The extended run reached **33/34 (97.1%)** in 11.5 seconds, with 19,254 input and 366 output tokens reported by the CLI. This includes cases used during iteration. The runtime now requires an explicit source, destination and cutover before a migration baseline command. This guard was added after the classification test.

## Engineering comparison · 16 December 2026

These results cover the baseline and two Ingenify sessions from the blinded evaluation. Each read-only Codex session received the same [three synthetic problems](../tests/scenarios/engineering.json) in one batch. The CLI used its default model and low reasoning effort. The exact model identifier was not recorded. The candidate results predate the performance changes.

The reviewing assistant scored anonymized answers before opening the assignment key. Each row covers a single batch, including CLI overhead. Cache hits varied. No repository edits or tool execution were requested.

| Context | Seconds | Input tokens | Output tokens | Assessment |
|---|---:|---:|---:|---|
| No added workflow | 13.92 | 17,530 | 426 | Two clear, one partial |
| Ingenify 0.1.0 | 13.31 | 18,936 | 404 | Two clear, one partial |
| Ingenify candidate | 13.49 | 18,586 | 425 | Two clear, one partial |

Each answer needed a correct diagnosis, a credible correction or comparison and a reproducible observable check. All three sessions identified the unsafe decrement and the loss of zero in the refactor. They rejected the confounded performance claim but proposed holding the application build constant while changing the service. A valid comparison needs distinct baseline and candidate builds with an identical workload. Keyword matching missed this distinction.

The revised performance route checks two distinct revisions, the same command, matching workload and output identifiers, repeated samples and a declared median threshold. Automated regression tests exercise those checks. This small study does not demonstrate engineering parity, superiority, time savings or representative token costs.

## Browser and release fixtures

The [bakery fixture](../tests/fixtures/web/structure.md) uses the same SQLite update as the command-line demo. On Chrome 158.0.8127.108, the browser check exercised 390×844 and 1280×900, keyboard activation, recovery after a failed network request, two competing reservations and dashboard width. Exactly one request succeeded (201) and the other received a conflict (409). The initial offer pages had no findings in the selected axe-core WCAG 2.0 and 2.1 A/AA rule sets. This limited automated sample does not establish accessibility conformance.

For a repeat run with Node.js, npm and Chrome installed, use a temporary dependency directory.

```sh
python3 -B scripts/demo.py
TOOLS=$(mktemp -d)
npm install --prefix "$TOOLS" --ignore-scripts --no-audit --no-fund playwright-core@1.66.0 axe-core@4.14.1
NODE_PATH="$TOOLS/node_modules" node tests/hosts/browser.cjs
NODE_PATH="$TOOLS/node_modules" python3 -B tests/hosts/visual.py
```

The bakery test writes two screenshots under `build/`. The museum booking test writes three under `build/booking/`. The server binds to loopback and exits after the test. The browser test is separate from the delivery checks. The native demo stages a local CLI artifact. The opt-in container case runs the CLI inside a network-isolated container, checks its version and reservation behavior and removes the container.

```sh
docker build --quiet --tag ingenify-boxes:local-test tests/fixtures/boxes
INGENIFY_DOCKER_TEST=1 PYTHONPATH=scripts python3 -B -m unittest discover -s tests -p test_container.py
```

## Reproduction and follow-up

With an authorized Codex CLI profile and network access, run the following separately from the offline suite. These commands consume model tokens and send synthetic prompts and selected workflow text to the configured model.

```sh
python3 -B scripts/benchmark.py --out build/benchmark-repeat
python3 -B scripts/benchmark.py --routing --extended --out build/benchmark-repeat
```

The engineering run compares a baseline with the current checkout. To include Ingenify 0.1.0, add `--previous /path/to/trusted-checkout` to the first command. The script reads the local principles, code-review and test-first skills from that directory. Use a fresh output directory for each comparison.

Pin the same available model with `--model` for future comparisons. Review the anonymous responses against the criteria above before opening `key.json`. Record the exact checkout, context digests, model, number of attempts and host. Changed procedures, model defaults and random order affect repeatability.

For a release decision, repeat on fresh copies of the same executable app with installed plugins, equivalent budgets and independent assessment. Track routing, completion, wrong approvals, stale proofs, state loss and cross-project contamination. Include further UI and accessibility cases, actual customer CI and an authorized nonproduction provider. Engineering parity and the target of 90% end-to-end completion remain open.
