# Contributing

Suggestions of new studies are welcome, including your own work.

## What belongs here

An empirical evaluation of a **healthcare AI agent**: an LLM or foundation-model controller that calls tools, keeps persistent memory, retrieves inside a multi-step loop, coordinates several LLM agents, or interacts over several steps with a simulated patient or record environment. Single-turn medical QA with a plain LLM, standards, and reviews are out of scope.

## How to suggest one

- **Issue:** use the *Suggest a study* form. Name the table or section that reports the endpoint for each cell you propose.
- **Pull request:** add a row to `data/studies.csv` (next free `C` id, `cited_in_safe_t = no`) and one row per cell to `data/links.csv`, then run

  ```bash
  python3 scripts/build_readme.py
  ```

  and commit the regenerated `README.md` and `docs/cells.md`. CI fails if they are out of date.

## How entries are checked

The maintainers code every new study against [docs/codebook.md](docs/codebook.md) from the full text before merging. A link is **direct** only when the endpoint scores the output of that agent part, or the experiment varies or ablates that part, for that dimension. Studies coded for the survey keep their survey codes; corrections to them are welcome as issues with the page or table that shows the problem.

`data/cells.csv` holds the grades published in the survey (snapshot of 4 October 2026). New studies appear in the lists and per-cell pages; the published grades change only in a later release of the survey's data, which will be noted in the changelog.
