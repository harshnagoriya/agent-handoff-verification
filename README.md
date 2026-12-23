# Agent handoff verification

[![Verify research artifacts](https://github.com/harshnagoriya/agent-handoff-verification/actions/workflows/verify.yml/badge.svg)](https://github.com/harshnagoriya/agent-handoff-verification/actions/workflows/verify.yml)

[**Read the author manuscript (PDF)**](paper/handoff.pdf) · [Paper citation](paper/citation.bib) · [Research page](https://harshnagoriya.dev/research/handoff/)

*Handoff Correctness in LLM Multi-Agent Systems: Contracts, Authority, and Recovery*  
Sushma Chowdary Mallampati and Harsh Sanjaykumar Nagoriya  
International Journal of Engineering and Future Technology · Vol. 23 · Published December 2026 · ISSN 2455-6432  
Repository DOI: [10.5281/zenodo.25222299](https://doi.org/10.5281/zenodo.25222299)

The public manuscript omits the authors’ postal addresses. The survey motivates this companion implementation. The simulation and CSV results were created separately after acceptance.

## Run locally

Use CPython 3.12 from the root of the repository. No external packages, network access or API keys are needed.

```sh
python3 -m unittest -v
python3 reproduce.py
git diff --exit-code -- results
```

## Can the parent accept this return?

[The model](handoff.py) implements the canary example from Section 7.3. The parent owns task t42. A specialist accepts a limited lease, reads the logs and reports a rollback. The parent compares the report with the assigned task, attempt, authority, versions and evidence. A successful commit closes the lease.

A retry can come from the same worker after reassignment. Checking the name alone would miss that the earlier attempt lost authority. The [tests](test_handoff.py) exercise this case and the authority intersection from Section 6.2.

[The experiment](reproduce.py) varies eight conditions independently. Each condition can be satisfied or violated, giving 256 input combinations. Every combination is checked with all eight predicates and then with each one omitted in turn. Every accepted return is submitted again to test duplicate handling.

| Configuration | Invalid first commits | Duplicate commits |
| --- | ---: | ---: |
| All predicates | 0 | 0 |
| Active lease check omitted | 1 | 2 |
| Any one of the other seven omitted, per configuration | 1 | 0 |

In the [2,304 rows](results/checks.csv), the first decision is the first failing check. With the active check disabled, both a clean return and a return without acceptance can commit twice. The inputs are deliberately balanced for coverage. Their counts do not estimate production failure rates.

The simulator checks a reported effect list and a symbolic evidence token. It never contacts a deployment or executes a rollback. It assumes complete reports, a trusted parent, one clock and sequential returns.

The [checksum manifest](SHA256SUMS) covers the tracked files other than itself. The workflow verifies the manifest before and after regenerating the outputs.
