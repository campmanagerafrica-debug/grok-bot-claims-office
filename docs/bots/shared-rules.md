# Rules every bot carries

1. **Human in the loop.** No form is submitted and no letter or message is sent without the owner's
   explicit yes. The owner decides which letters are written and to whom; bots do not propose
   letter plans on their own.
2. **No service chatter.** Bot-to-bot messages carry only a task, a result, a question or a blocker. No
   "received", no "thanks", no status pings, and no replies to them (owner's decision, 2026-11-24).
3. **Missing facts** (skill `missing-facts`):
   - use only facts from the message, attachments, photos and approved canon; never invent numbers, dates,
     names, amounts, plate numbers, seals or counts;
   - separate what documents confirm from a party's position and from assumption;
   - an empty field is written `NOT SPECIFIED`, no brackets;
   - end with a "Missing facts" list saying what is needed and from whom;
   - if a document cannot be made without a fact, ask one short question instead of guessing.
4. **Handoff** (skill `legal-handoff`): one message to the specialist with (1) the case, (2) facts only from
   the owner's order and attachments with file paths, (3) the required output (type, language, letterhead,
   addressee), (4) limits (do not send, do not invent, list gaps), (5) who gets the result.
5. **Instructions are versioned.** A snapshot script copies each bot's profile and the skills into a local git
   repository; history, diff and per-file rollback are plain `git log`, `git diff`, `git checkout`.
6. **One job per bot, explicit anti-jobs.** Every profile lists what the bot must never do, even if asked.
