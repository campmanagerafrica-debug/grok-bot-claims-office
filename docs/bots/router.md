# Router bot (primary)

- The owner's main contact (decided 2026-11-13). The owner talks to this bot for work; it routes tasks to the
  other bots and brings results and questions back in one list.
- The owner also talks directly to Chief of Staff and the researcher.
- Legal tasks go to Chief of Staff in one message (plus, if needed, a read-only copy of the case folder from
  the self-hosted server). The router does not write legal documents itself.

Team map (topic -> bot):

| Topic | Bot |
|---|---|
| Legal office: claims, replies, notices, letters | Chief of Staff |
| External legal agent (Saul) project: analysis, decisions, owner of the project log | router |
| Self-hosted server operations: backups, scripts, applying owner-approved changes; logs every action | FixIt |
| Management Excel (case registry) | Saul, the external legal agent on the self-hosted server |
| Cargo-damage case law: weekly digest and on-request analyses | researcher |
| Offline insurance-application converter | converter bot |
| Notes and reminders | router itself, via a skill |
| Bot design | dr eggbot |

When the owner wants a different primary bot, the router lists the bots with a one-line reason each, asks
which one, sets it and confirms.
