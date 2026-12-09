# A Grok Bot team for a one-person claims office

A project built and run by a team of **Grok Bots** that helps one person run the legal and claims side of
a freight-forwarding business: cargo-damage claims, damage notices, insurance applications, correspondence
with carriers and foreign agents. A primary **router bot** talks to the owner and hands work to specialist bots: a legal office
(Chief of Staff, Documents), a server operator (FixIt), a case-law researcher, a converter project bot and
a bot designer (dr eggbot).

The point of the project is not autonomy. It is **delegation with brakes**: every bot has one job, bots never
send or submit anything without the owner's explicit yes, and every change they make to a system is dry-run
first, backed up, logged and reversible.

> This repository is a sanitized showcase. Client names, case numbers, documents, registries, server
> addresses and credentials are not included. All client data was removed or replaced with fictional
> examples.

## The problem

A freight forwarder's claims office handles many parallel cases: a damaged or lost shipment, a claim to a
carrier or an insurer, notices to a foreign agent, a registry of every case and its money status. In this
office that is one person. The work is repetitive but high-stakes: a wrong figure in a letter or a forgotten
registry edit has real cost. Typical pain points:

- documents arrive in many formats (text PDFs, scans, photos) and must be re-typed into insurer forms;
- one status change meant editing 5-8 files by hand, and they drifted apart;
- a bot that "helpfully" writes or sends the wrong thing is worse than no bot.

## Architecture

```mermaid
flowchart TD
    Owner([Owner]):::human
    Router["<b>Grok Bot</b><br/>primary router<br/>routes tasks, reports back in one list"]:::grok

    subgraph Team["Grok Bot team"]
        direction LR
        Chief["<b>Chief of Staff</b><br/>runs the legal office,<br/>checks results"]:::grok
        Docs["<b>Documents</b><br/>damage notices,<br/>letters on letterhead"]:::grok
        FixIt["<b>FixIt</b><br/>server operator:<br/>backups, approved changes, log"]:::grok
        Res["<b>Researcher</b><br/>weekly case-law digest"]:::grok
        Conv["<b>Converter bot</b><br/>offline insurance<br/>converter project"]:::grok
        Egg["<b>dr eggbot</b><br/>designs new bots<br/>from an approved draft"]:::grok
    end

    Ext["Saul: an external legal agent<br/>on a self-hosted server<br/>(governed by the Grok bots)"]:::ext

    Owner <--> Router
    Router --> Chief --> Docs
    Router --> FixIt
    Router -.-> Res
    Router -.-> Conv
    Router --> Egg
    Egg -. "creates after owner approves" .-> Conv
    Owner <-. "direct" .-> Chief
    Owner <-. "direct" .-> Res
    Owner <-. "direct" .-> Conv
    FixIt -- "governs" --> Ext

    classDef human fill:#fff3cd,stroke:#b8860b;
    classDef grok fill:#e8f0fe,stroke:#1f6feb;
    classDef ext fill:#f2f2f2,stroke:#999,color:#555,stroke-dasharray: 4 3;
```

The owner can talk to the specialists directly; the router is the single entry point for everything
else and reports back in one list.

### Rules that make it safe to delegate

1. **Nothing leaves without a yes.** No form is submitted and no letter or message is sent without the
   owner's explicit yes. Bots that prepare outgoing documents or fill in forms stop and show the result to
   the owner first.
2. **No service chatter between bots.** Messages carry only a task, a result, a question or a blocker: no
   "received", no "thanks", no status pings. This keeps the owner's attention for real decisions.
3. **Facts, not guesses.** Missing facts are listed as `NOT SPECIFIED` and asked for; numbers, dates and
   names are never invented. Researcher bots open every source in the run and mark their own comments.
4. **One job per bot, with explicit anti-jobs** (what it must never do, even if asked).
5. **Instructions are versioned.** A snapshot script copies every bot's instruction profile and skills into a
   local git repository (13 bot profiles tracked across 11 snapshots since 2026-11-25). Diff, history and
   per-file rollback are plain git.

Anonymized instruction excerpts: [docs/bots](docs/bots/README.md).

## What Grok does

- **Router (Grok Bot)**: the owner's main contact. Routes tasks by topic to the specialists, hands legal
  tasks to Chief of Staff, brings results and questions back in one list, and keeps the project notes.
- **Chief of Staff and Documents**: a small legal office. Chief hands a case to Documents in one structured
  message, checks the result against the case documents and the reference sample, and returns it with a
  list of NOT ESTABLISHED facts and questions for the owner.
- **FixIt**: the operator of the owner's server. Works only through the router, makes a backup and rollback
  plan before important changes, and logs every action.
- **Researcher**: a weekly case-law digest on cargo damage, free sources only, every source opened and every
  link checked in the run.
- **Converter bot**: leads an offline converter from client documents to the insurer's application form
  (discussion stage).
- **dr eggbot**: designs new bots. The owner approves the full draft profile, the bot is created only after
  that, and the live profile is compared with the approved text.
- **Engineering work**: the case lifecycle tool, its 57 checks and the sandbox rehearsals were developed
  through the Grok Bot team.
- **Telegram bridge**: an experiment on top of an open-source project; see
  [integrations/telegram-bridge](integrations/telegram-bridge/README.md) for credit, license and the local
  patch.

## A secondary component: an external legal agent on a self-hosted server

Besides the Grok team, the owner has an external legal agent ("Saul") on a self-hosted server that works on
cargo-damage claims. The Grok bots do not replace it; they **govern it**: the router analyzes and plans changes
with the owner, and FixIt applies only the changes the owner approved, using a read-only SSH key for analysis
and keeping a backup, a tested rollback and a log entry for every action.

The governance rules (dry-run first, new file + pointer last, reconciliation check, git changelog) are
described in [docs/external-agent-safety-model.md](docs/external-agent-safety-model.md).

## The case lifecycle tool (`case.py`)

The Grok team designed and tested a single command that replaces 5-8 manual edits when a case is opened,
archived, reopened or changes money status. It runs on the self-hosted server for the external legal agent. Its design is
safety-first: dry-run by default, `--apply` recomputes the plan and re-checks file hashes, lock file,
automatic rollback on any commit failure, STOP if the operation would add an inconsistency, warnings need a
human's OK, exit codes `0` ok, `3` warnings, `1` STOP, `2` refusal, `4` failed and restored, `5` busy.

The production script is bound to a private registry layout, so **it is not published**. What is here:
[docs/case-py-design.md](docs/case-py-design.md) (design and test summary) and
[examples/safe-apply](examples/safe-apply), a small generic implementation of the same pattern with its own
tests:

```
cd examples/safe-apply && python3 -m unittest tests/test_safe_apply.py -v
```

## Results (only what can be verified from files)

| What | Result | Source |
|---|---|---|
| Lifecycle tool test report | **57 of 57** checks PASS (dry-run, apply, rollback byte-exactness, failure injection at 5 commit points, locking, SHA races, refusals) | production `tests/RESULTS.md` (not re-run in this repo: fixtures hold client data) |
| Generic safe-apply example | **7 of 7** tests pass | `examples/safe-apply/tests`, run when this repo was prepared |
| Telegram bridge patch | upstream 97/97 tests; with the patch **99/99** (`node --test`) | run on a fresh clone when this repo was prepared |
| Registry reconciliation | 247 of 247 cases matched at the last logged check (36 active, 211 archived) | project log |
| Bot instruction history | 13 bot profiles, 11 snapshots, since 2026-11-25 | the history repository |
| Operations log | 1,079 lines; one entry per server action | project log |

No time-saved or accuracy percentages are claimed: they have not been measured.

## Roadmap

- **Offline insurance-application converter** (discussion stage; a bot owns the project): a single offline HTML
  file that turns a client's document package into the insurer's Excel application, highlights disagreements
  between documents and never sends data anywhere. Mockup: [docs/converter-mockup.svg](docs/converter-mockup.svg)
  (fake data), notes: [docs/converter-design.md](docs/converter-design.md).
- Weekly scripted self-check of the rules (do not rely on instruction text in long sessions).
- Verifying the insurer form's drop-downs survive a JavaScript writer.

![Converter mockup](docs/converter-mockup.svg)

## Repository layout

```
README.md  LICENSE  THIRD_PARTY_NOTICES.md
docs/bots/                      anonymized instruction excerpts
docs/external-agent-safety-model.md   governance of the external legal agent
docs/case-py-design.md          lifecycle tool design
docs/converter-design.md        converter notes
docs/converter-mockup.html/.svg illustrative mockup, fake data
examples/safe-apply/            generic dry-run/apply/rollback pattern + tests
integrations/telegram-bridge/   patch on top of an open-source project, with credit
```

## License

MIT for the original content (see [LICENSE](LICENSE)); third-party notice in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
