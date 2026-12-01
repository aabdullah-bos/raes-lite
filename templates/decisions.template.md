# Decisions

Agents may add entries with status `proposed`. Only a human changes a status. The statuses are:

- `proposed`: suggested, not decided. Nobody relies on it. A slice that depends on it raises a flag, the same as an open Unknown.
- `accepted`: decided. Agents follow it. Every accepted entry names what would confirm or overturn it.
- `superseded by D-xxx`: replaced by a newer entry. Agents follow the newer one.
- `promoted`: now an invariant in `AGENTS.md`. Agents follow the invariant; this row records why it exists.

The log is append-only except for the Status cell, which a human may change. To change a decision itself, add a new entry and set the old one to `superseded by` it.

| ID | Status | Decision | Why | Confirm or overturn when | Date |
|---|---|---|---|---|---|
<!-- Example:
| D-001 | accepted | Use tag schema X for images | Consumers look up images by tag | Audit logs show no consumer uses name-based lookup | YYYY-MM-DD |
-->
