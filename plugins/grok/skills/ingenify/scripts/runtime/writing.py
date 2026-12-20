"""Report literal changes for human review, never a verdict on accuracy or authorship."""
import re
from collections import Counter

LITERALS = re.compile(
    r"(?P<block>^`{3}[^\n]*\n[\s\S]*?^`{3}[ \t]*$|^~~~[^\n]*\n[\s\S]*?^~~~[ \t]*$)"
    r"|(?P<inline>`[^`\n]+`)"
    r"|(?P<link>https?://[^\s<>()]+(?<![.,;:!?])|(?<=\]\()[^\s)]+)"
    r"|(?P<placeholder>\{\{[^{}\n]+\}\}|\$?\{[\w.-]+\}|%(?:\d+\$)?[sdf])"
    r"|(?P<flag>(?<!\w)--[a-zA-Z][\w-]*(?:=[^\s]+)?)"
    r"|(?P<quantity>(?<!\w)[+-]?(?:[$€£][ \t]?)?\d+(?:[.,:/-]\d+)*"
    r"(?:[ \t]?(?:%|€|£|\$|(?:USD|EUR|GBP|ms|s|min|h|[KMGT]i?B|px|rem|em|kg|g|km|cm|mm|m)\b))?)",
    re.MULTILINE,
)


def compare(original, revision):
    def tokens(text):
        return Counter((m.lastgroup, m.group()) for m in LITERALS.finditer(text))

    before, after = tokens(original), tokens(revision)
    # Keep code and URLs out of logs. Review the diff in the source editor.
    def counts(changes):
        result = Counter()
        for (kind, _), n in changes.items():
            result[kind] += n
        return dict(result)

    return {"review_required": before != after, "removed": counts(before - after),
            "added": counts(after - before)}
