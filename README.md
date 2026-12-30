# The document extraction playbook

[![License: MIT](https://img.shields.io/github/license/seyhunak/document-extraction-playbook?color=0B5563)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/seyhunak/document-extraction-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/document-extraction-playbook/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/seyhunak/document-extraction-playbook?color=0B5563&logo=github)](https://github.com/seyhunak/document-extraction-playbook/forks)
[![Open issues](https://img.shields.io/github/issues/seyhunak/document-extraction-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/document-extraction-playbook/issues)
[![Last commit](https://img.shields.io/github/last-commit/seyhunak/document-extraction-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/document-extraction-playbook/commits/main)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-0B5563)](CONTRIBUTING.md)

[![Built with Claude Code](https://img.shields.io/badge/Built_with-Claude_Code-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![Co-authored by Claude Opus 5.6](https://img.shields.io/badge/Co--authored_by-Claude_Opus_5.6-D97757?logo=anthropic&logoColor=white)](https://github.com/seyhunak/document-extraction-playbook/commits/main)

Nine ways to turn documents into data you can trust. Each method gets a diagram, pseudocode, evidence and the ways it fails. It comes as a 21-page PDF, a 20-slide deck you can edit and present, an 80-second GIF of the slides and a small program that shows which check catches which error.

**[Read the playbook (PDF)](Document-extraction-playbook.pdf)** · **[Download the slide deck (PPTX)](https://github.com/seyhunak/document-extraction-playbook/raw/main/Document-extraction-playbook.pptx)** · **[Open the animated version (GIF)](Document-extraction-playbook.gif)** · **[Read the blog post](https://seyhunakyurek.com/blog/document-extraction-playbook)**

![Animated preview of all 20 slides, from the four kinds of error through the nine methods, a worked example and a six-week plan](Document-extraction-playbook.gif)

## The idea

Your system reads 99% of the fields correctly. But if a document has 65 fields, only about half of your documents come out with every field right. The hard part is to know which field is wrong, and a field can be wrong in four ways:

| Error | Example | What catches it |
|---|---|---|
| **Wrong value** | One digit of the date was misread | Looking for the value on the page |
| **Wrong place** | It is a real date, but it is the order date | The label in the quote, your own lists |
| **Missing** | The date is there, and the field came back empty | Required fields, row counts |
| **Invented** | There is no date, and one was returned anyway | Looking for the value on the page |

"Wrong place" is the hardest to catch, because the value is real and it is printed on the page.

## The nine methods

| | Answers | Best for | How it usually fails |
|---|---|---|---|
| **1. Text and rules** | How do you read the page? | Forms, statements | A layout changes |
| **2. OCR, then extract** | How do you read the page? | Clean scans | Misread digits |
| **3. Read the page image** | How do you read the page? | Varied layouts | Confident misreading |
| **4. Sort and split first** | Is it long or mixed? | Scanned mail | A wrong split |
| **5. Section by section** | Is it long or mixed? | Contracts, reports | Rows go missing |
| **6. Point to the source** | Is it right? | Anything reviewed | Right words, wrong line |
| **7. Check with code** | Is it right? | Amounts, dates, IDs | Blind to names |
| **8. Read it twice** | Is it right? | Payments, contracts | Shared mistakes |
| **9. Review single fields** | What about the rest? | What the checks flag | Clicking by reflex |

## Try the example

Forty invented invoices, 12 fields each, with planted errors. 96% of the fields are right. How many invoices are?

```bash
git clone https://github.com/seyhunak/document-extraction-playbook
cd document-extraction-playbook
python3 src/example/extract_check.py
```

It runs offline and needs only Python 3.9 or later. Output:

```text
40 documents, 480 fields

Fields right        462 of 480 = 96.2%
Documents all right 26 of 40 = 65.0%

Check               Errors caught  Good fields sent  Documents all right after review
found on the page         8 of 18                 0                          32 of 40
rules in code             5 of 18                10                          30 of 40
second reading           13 of 18                 8                          35 of 40
all three                15 of 18                18                          37 of 40

Caught, by kind       wrong value   wrong place       missing      invented
found on the page          5 of 5        0 of 8        0 of 2        3 of 3
rules in code              4 of 5        1 of 8        0 of 2        0 of 3
second reading             4 of 5        5 of 8        2 of 2        2 of 3
all three                  5 of 5        5 of 8        2 of 2        3 of 3

A person looks at 33 of 480 fields (6.9%). 3 errors get past all three checks:
   d15 issue_date: wrong place
   d17 issue_date: wrong place
   d23 supplier_vat: wrong place
```

To list the fields a person should look at, run `python3 src/example/extract_check.py --list`.

To check your own documents, save the fields you have already extracted:

```json
{"fields": ["net", "tax", "total"],
 "rules": {"required": ["total"], "sum": [["net", "tax", "total"]]},
 "docs": [{"id": "d1", "text": "the text of the page",
           "read":   {"net": "100.00", "tax": "20.00", "total": "120.00"},
           "second": {"net": "100.00", "tax": "20.00", "total": "120.00"},
           "truth":  {"net": "100.00", "tax": "20.00", "total": "120.00"}}]}
```

```bash
python3 src/example/extract_check.py --data my.json
```

`second` is optional. `truth` holds the right answers, and `--list` works without it. Use `null` for an empty field. The rules are `required`, `sum` (the last field is the total), `percent` (base, rate, result), `order` (first date, second date) and `iban`.

**The invoices and their errors are invented, and no model produced the readings.** The counts show how the checks differ, not how often they work. The program does not read documents. It compares values exactly as printed, expects amounts like `1,240.00` and dates like `26 Mar 2026`, and treats a match anywhere in the text as found. Remove personal data before you share a file.

## What's inside

| Topic | PDF page | Slide |
|---|---|---|
| Five rules | 2 | – |
| Four ways to be wrong | 3 | 2 |
| Find your method | 4 | 3–4 |
| The nine methods | 5–13 | 5–13 |
| Side-by-side comparison | 14 | 14 |
| Write the field list | 15 | 15 |
| Put the methods together | 16 | – |
| How good is good enough | 17 | 16 |
| Which check catches what | 18 | 17 |
| Six weeks to one document type | 19 | 18 |
| Printable checklist | 20 | – |
| Sources | 21 | 20 |

The deck has speaker notes on every slide. Its tables and diagrams are native objects, and its colors come from the theme, so you can rebrand it in PowerPoint.

## Sources

| Source | Used for |
|---|---|
| [The American Medical Directory Panel, 2026](https://arxiv.org/abs/2611.25218) | Rules against a model, and combining both |
| [VAREX, 2026](https://arxiv.org/abs/2603.15118) | Text that keeps its layout |
| [OCR Hinders RAG, 2025](https://arxiv.org/abs/2412.02592) | What reading errors cost later |
| [Vision language models are blind, 2024](https://arxiv.org/abs/2407.06581) | What models miss in pictures |
| [LLMs for Page Stream Segmentation, 2024](https://arxiv.org/abs/2408.11981) | Splitting piles of pages |
| [ExtractBench, 2026](https://arxiv.org/abs/2602.12247) | Asking for many fields at once |
| [Evaluating Verifiability in Generative Search Engines, 2023](https://arxiv.org/abs/2304.09848) | Sources that do not support the answer |
| [Correlated Errors in Large Language Models, 2025](https://arxiv.org/abs/2506.07962) | Models that share mistakes |
| [Barchard and Pace, 2011](https://doi.org/10.1016/j.chb.2011.04.004) | Checking by eye |

Several are preprints, and some measure something close to field extraction, not the thing itself. They measure different things, so do not compare numbers across pages. For each one, the abstract or the passage with the quoted figures was checked, not every page.

The four kinds of error, the choice of methods, the plan and the checklists are this playbook's recommendations, not findings from these sources. The pseudocode is illustrative and has not been run. The example has been run and tested. None of this is legal advice.

### Not affiliated

This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named here. Names and trademarks belong to their owners.

## Build it yourself

You need Node.js 18 or later and Python 3.9 or later. The PDF build downloads fonts from Google Fonts, so it needs a network connection.

```bash
npm install
npx playwright install chromium
npm test
npm run build
```

`npm run build` makes the PDF and the deck. To make one, use `npm run pdf` or `npm run deck`.

The GIF is made separately from the finished deck. It needs [Poppler](https://poppler.freedesktop.org/) and [ffmpeg](https://ffmpeg.org/). Export the deck to PDF from Keynote, PowerPoint or another app, then run:

```bash
npm run gif -- slides.pdf
```

On a Mac, `npm run gif` without a file tries to export through Keynote for you.

Edit the sources, not the finished files:

```text
src/content/methods.json   The nine methods, shared by the PDF and the deck
src/playbook/build.py      The other PDF pages, diagrams and styles
src/deck/build.js          The other slides, charts and speaker notes
src/deck/gif.js            GIF export from the finished deck
src/example/               The worked example, its data and its tests
```

## Contributing

Corrections, better evidence and lessons from real systems are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

See also the companion playbooks on [going live](https://github.com/seyhunak/go-live-playbook), [human in the loop](https://github.com/seyhunak/human-in-the-loop-playbook), [AI evals](https://github.com/seyhunak/ai-evals-playbook), [RAG architectures](https://github.com/seyhunak/rag-architectures-playbook), [agent security](https://github.com/seyhunak/agent-security-playbook), [AI cost](https://github.com/seyhunak/ai-cost-playbook), [MCP implementation](https://github.com/seyhunak/mcp-implementation-playbook) and [AI-native software delivery](https://github.com/seyhunak/ai-native-sdlc-playbook).

## License

[MIT](LICENSE). You can use, adapt and share the playbook and its source, including commercially, if you keep the copyright notice. Cited figures belong to their publishers.
