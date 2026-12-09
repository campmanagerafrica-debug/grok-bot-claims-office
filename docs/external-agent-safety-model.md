# External legal agent ("Saul"): workflow and safety model

**What it is.** "Saul" is an external legal agent on a self-hosted server that works on cargo-damage
claims for a freight forwarder: it reads case folders, drafts replies and maintains a management registry (an
Excel workbook). The Grok Bot team does not
replace it; it analyses, audits and operates around it: it reads the server over a read-only SSH key, designs
changes with the owner, and a dedicated operator bot (FixIt) applies only the changes the owner approved.

**Why it needs a safety model.** The registry and the case folders are the working memory of a one-person
claims office. A forgotten edit in one of 5-8 places makes them drift apart, and nobody notices until a report
is wrong. Early audits also found changes made by the bot without a recorded approval. The rules below are the
response.

## Rules

1. **One operator.** Changes on the server are made by the operator bot, on the owner's explicit approval,
   and only through the router. The read-only key used for analysis cannot write.
2. **Backup before important or destructive changes**, with a rollback script created *before* the change and
   tested in a sandbox. Routine work on a case (adding documents, standard registry updates) does not need a
   full backup (owner's decision of 2026-11-08 and 2026-11-10).
3. **Every action is logged** in a project log: what, why (owner's decision quoted), backup, rollback,
   checksum of changed files, report path. The log is currently 1,079 lines.
4. **Registry files are never edited in place.** Each change creates a new file, and a small pointer file
   (file name + SHA-256 + parent) is switched last. Rollback is "point back to the parent".
5. **Consistency check.** A reconciliation script compares the registry with the case index, the lists sheet
   and the folder tree; it is run after every change and compared against a frozen baseline that is never
   updated by the tools. At the last logged check: 247 of 247 cases matched, 36 active and 211 archived.
6. **Git changelog for rules.** Changes to the bot's rule files are committed on a separate branch, pushed
   without force, with no pull request or merge opened without the owner's decision; the changelog records the
   file hashes before and after.
7. **Dry-run by default** for every lifecycle command (see [case-py-design.md](case-py-design.md)).
8. **Secrets stay out.** Tokens, env files and the runtime config are never printed, logged or copied to the
   Grok side.

## Example from the log (shape of one entry, content generalized)

> *Owner decision quoted* -> sandbox rehearsal on a copy -> new registry file written, pointer switched ->
> reconciliation run (counts and baseline hash unchanged) -> rollback script path -> "gateway not touched,
> bot and chat not written to".
