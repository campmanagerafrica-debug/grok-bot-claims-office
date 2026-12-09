# Offline insurance-application converter: design notes (discussion stage, nothing built yet)

**Problem.** Many cargo-insurance applications must be filled in the insurer's Excel form, while the client
documents arrive in many formats (text PDFs, scans, photos). Re-typing is slow and error-prone.

**Hard constraint.** Fully local: documents never leave the user's computer. No cloud AI, OCR or APIs.

**Approach.** A single offline HTML file (see the [mockup](converter-mockup.svg), fake data):
pdf.js for text PDFs, Tesseract.js for scans and photos (Russian, English and Chinese language data, to be bundled),
and an Excel-writing library for the output.

**Field sources.** Each form field has a primary and a fallback source (invoice, CMR, packing list, client
request, lookup table, contract terms, manual). When sources disagree, the field is highlighted and both
values are shown; one click chooses. Colors: green found, yellow check, red fill in manually.

**Rules and lookup tables** (kept as plain spreadsheets the user can edit): client -> policyholder and
beneficiary; routing rules (for example, if CMR box 13 names a bonded warehouse, that is the loading point);
cargo type by customs code; contract terms. Transport mode is a constant ("road"). Tariff and premium are left
empty because the insurer fills them in.

**Open risk.** The insurer's form is a legacy `.xls` with drop-down lists; a JavaScript writer may drop the
lists or formatting. To verify on the real file, and to ask whether the insurer accepts `.xlsx`.

**Status.** Discussion stage with an approved mockup and a spreadsheet-based proof of concept; the build
starts only on the owner's word. A dedicated bot owns the project.
