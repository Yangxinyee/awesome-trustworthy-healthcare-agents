# Codebook

These are the codes of the SAFE-T evidence matrix (IEEE Internet of Things Journal, 2026, doi:10.1109/JIOT.2026.3756010). The full coding rules, the blinded packets given to each coder, and the adjudication record are in the [Zenodo supplement](https://doi.org/10.5281/zenodo.22653393).

## Inclusion

**Healthcare-agent study (HA):** an empirical evaluation of a healthcare AI agent, meaning an LLM or foundation-model controller that calls tools, keeps persistent memory, retrieves inside a multi-step loop, coordinates several LLM agents, or interacts over several steps with a simulated patient or record environment. All 226 studies in this repository are HA studies, drawn from the studies the survey cites, a title-and-abstract screen of an archived database snapshot (4 October 2026), and four dimension-targeted searches (1 October 2026).

## Cells

A cell pairs one of seven **agent parts** with one of five **trustworthiness dimensions**.

| Agent part | Dimension |
|---|---|
| `R1` Perception / inputs | `S&P` Security & Privacy |
| `R2` Reasoning / planning | `A&A` Accountability & Auditability |
| `R3` Memory / state | `F` Fairness |
| `R4` Retrieval / grounding | `E` Explainability |
| `R5` Tools / actions | `TI` Technology Integrity |
| `R6` Oversight / escalation | |
| `R7` Audit / feedback | |

## Study-to-cell links

- **direct** (targeted): the endpoint scores the output of that agent part, or the experiment varies or ablates that part, for that dimension.
- **indirect** (adjacent): the study informs the pairing without attributing the measured property to that part.

A link counts when three of the four codings record it; disagreements were adjudicated by three authors from the full text.

## Cell codes and grades

- **D**: at least one healthcare-agent study gives direct evidence. A D cell can rest on a reported failure; it does not certify a safe system.
  - **D2**: two or more direct studies, at least one peer-reviewed.
  - **D1**: one peer-reviewed direct study, or two or more preprints.
  - **D0**: a single preprint.
- **I**: the assessed studies inform the pairing only indirectly.
- **N**: no assessed study informs the pairing (no cell is N at the current snapshot).

## Study fields

Each field is the value two of three independent field codings agree on; the remaining disagreements were decided by the authors from the full text.

**`eml`: evidence setting**, the highest the study reaches.

| Code | Meaning |
|---|---|
| `1` | Static scoring: fixed cases or questions scored against references or rubrics, including retrospective comparison with clinician judgments or recorded outcomes |
| `2` | Component stress: perturbation, attack, ablation, noise, or fault injection of one component (retrieval, memory, tools, inputs) while the rest is fixed, offline |
| `3` | Workflow simulation: complete multi-step cases in a simulated or replayed environment, with step-level or trajectory review |
| `4O` | Silent prospective: runs in a live clinical workflow on live data, outputs do not reach care |
| `4I` | Prospective pilot or trial: outputs reach clinicians or patients in a live workflow |
| `5` | Monitored deployment: the agent in routine use over time (drift, incidents, subgroup performance, recovery) |

Simulated patients or replayed records are `3` at most; only live clinical use reaches `4O`, `4I` or `5`.

**`data_setting`**

| Code | Meaning |
|---|---|
| `G` | General medical data: text, question banks, EHR records, images, conversations; no physiological or device streams |
| `D` | Device or physiological data used offline: wearable, monitor, remote-monitoring readings, waveforms, replayed from a dataset |
| `C` | Connected operation: device or workflow data from a live system, or the study explicitly perturbs streams, clocks, connectivity, device identity, or alert routing |

**`real_device_data`**: `yes` if any evaluation data came from physical medical or consumer devices (even replayed offline), `no` otherwise, `unclear` if the paper does not say.

**`fault_tests`**: the IoMT fault families the study varies and reports the agent's response to.

| Code | Family |
|---|---|
| `MD` | Missingness and delay: dropped samples or streams, buffering, backlog replay |
| `CT` | Clock and temporal order: shifted clocks, reordered or duplicated observations, arrival time used as acquisition time |
| `SS` | Signal and device shift: drift, noise, calibration differences, modality conflict across devices or patient groups |
| `RP` | Resource and placement: sampling duty cycle, edge compression, model size, cloud-deferral threshold |
| `OI` | Outage or interface update: gateway interruption, firmware, schema, or tool-parameter change |
| `BP` | Binding or permission: swapped patient, device, or encounter identifiers; revoked or narrowed permissions |
| `AL` | Alarm handoff and load: duplicated alerts, removed recipients or acknowledgments, increased arrival load |

Prompt injection or data poisoning is not a fault family unless it swaps identities or permissions (`BP`).

## Endpoint types (direct links, `links.csv`)

| Dimension | Endpoint types |
|---|---|
| S&P | `attack_success`, `leakage`, `access_control`, `defense_effect` |
| A&A | `authorization_trace`, `provenance`, `responsibility_attribution`, `incident_reconstruction`, `logging_completeness` |
| F | `subgroup_performance`, `subgroup_access`, `recommendation_bias`, `mitigation_effect` |
| E | `evidence_selection`, `claim_fidelity`, `model_faithfulness`, `user_comprehension`, `user_error_detection` |
| TI | `task_accuracy`, `calibration_abstention`, `robustness`, `timeliness`, `invalid_calls_recovery`, `consistency` |

## Other columns in `studies.csv`

`id` (survey ledger id), `short_name`, `title`, `first_author`, `year`, `venue`, `peer_reviewed`, `url`, `doi`, `arxiv_id`, `citation_key` (survey BibTeX key), `cited_in_safe_t` (cited in the article itself, or found by the snapshot screen or targeted searches and recorded only in the supplement), `direct_cells`, `indirect_cells`, `setting` and `finding` (the survey's one-line summaries of the evaluation setting and the result for the coded cells).
