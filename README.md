# lc-discrepancy-cases

[![tests](https://github.com/philipp-gandolfi/lc-discrepancy-cases/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/lc-discrepancy-cases/actions/workflows/tests.yml)

**A letter of credit pays against documents, not goods. lc-discrepancy-cases checks a presentation against the credit's terms and the UCP 600 rules that most often cause a refusal, and ships fifteen worked scenarios that show each discrepancy on its own.**

Independent open-source project. Not affiliated with or endorsed by the International Chamber of Commerce. The rules paraphrase UCP 600 by article number; the ICC text itself is not reproduced. Not legal or banking advice.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/lc-discrepancy-cases?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `lc-check demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/lc-discrepancy-cases
cd lc-discrepancy-cases
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
lc-check demo
```

## What you will see

```text
MODEL data: 15 invented presentations under one invented credit.
S-01  Clean presentation                                   clean
S-02  Presented 25 days after shipment                     LC-02 art. 14(c)
S-03  Presented after expiry                               LC-01 art. 6(e), LC-02 art. 14(c)
S-04  Shipped after the latest shipment date               LC-03 credit terms
S-05  Invoice in euros                                     LC-04 art. 18(a)(iii)
S-06  Invoice above the credit amount                      LC-05 art. 18(b), 30(a)
S-07  'About' allows 10 percent more                       clean
S-08  Quantity short, stated in individual items           LC-06 art. 30(a), 30(b)
S-09  Bulk quantity 4 percent short is within 5 percent    clean
S-10  Goods description does not correspond                LC-07 art. 18(c)
S-11  Partial shipment where prohibited (half the items)   LC-06 art. 30(a), 30(b), LC-08 art. 31
S-12  No on-board notation                                 LC-09 art. 20(a)(ii)
S-13  Bill of lading notes damaged packing                 LC-10 art. 27
S-14  Insurance at 100 percent of CIF value                LC-11 art. 28(f)(ii)
S-15  Insurance dated after shipment                       LC-12 art. 28(e)
```

## The problem

An exporter can ship perfect goods and still not be paid on time because a document is late, a number is off or the bill of lading carries a clause. The bank examines the documents, not the goods; a discrepancy found after shipment is expensive to fix. Most of these errors are mechanical and can be caught before presentation.

## What it does

`lc-check check presentation.json` compares one credit and one presentation and names each discrepancy with its UCP 600 article:

| Rule | Article | Check |
|---|---|---|
| LC-01 | 6(e) | Presented on or before expiry |
| LC-02 | 14(c) | Presented within the period after shipment (21 days unless the credit says otherwise) |
| LC-03 | credit terms | Shipped by the latest shipment date |
| LC-04 | 18(a)(iii) | Invoice in the credit's currency |
| LC-05 | 18(b), 30(a) | Drawing within the credit amount (10 percent more if "about") |
| LC-06 | 30(a), 30(b) | Quantity within tolerance: 10 percent with "about", 5 percent for bulk, none for items |
| LC-07 | 18(c) | Invoice goods description corresponds with the credit |
| LC-08 | 31 | No partial shipment where the credit prohibits it |
| LC-09 | 20(a)(ii) | Bill of lading shows shipment on board |
| LC-10 | 27 | Transport document is clean |
| LC-11 | 28(f)(ii) | Insurance covers at least 110 percent of the CIF value when the credit is silent |
| LC-12 | 28(e) | Insurance dated no later than shipment |

`lc-check demo` runs fifteen invented scenarios, one clean and fourteen that each break or test one rule.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

Twelve rules cover common, mechanical discrepancies only. Banks also apply international standard banking practice (ISBP 821), which is not encoded; the description check compares normalized text and will flag differences a bank might accept. Banking-day extensions (article 29) and the bank's examination period are not modeled. Every scenario is invented.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/lc-discrepancy-cases`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
