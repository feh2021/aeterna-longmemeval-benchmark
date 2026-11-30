# Technical Report: Evaluating Aeterna V5 Zero-Cost Local Rust Memory on LongMemEval_S

**Authors:** Felipe Araujo dos Santos & Jonathan Moreira dos Santos (`felipe.araujo.france@gmail.com`)  
**System:** Aeterna V5 (Proprietary Native Rust Local Memory Engine)  
**Benchmark:** `LongMemEval_S` (*Wu et al., ICLR 2025* — `500` questions, `~115k` tokens/haystack)  
**Certification:** Dual-Judge Independent Evaluation (`gpt-4o-2024-08-06` + `gemini-3.8-flash`)  

---

## Abstract

Long-term conversational memory systems typically rely on cloud-hosted dense vector databases, GPU embedding pipelines, or write-time LLM summarization and graph-extraction agents — incurring significant ingestion latency, recurring token costs, and third-party data exposure. We evaluate **Aeterna V5**, a strictly local, deterministic Rust + SQLite memory architecture operating at **US$ 0.00 cloud ingestion cost** on a commodity laptop CPU (`Intel Core i5-1035G1`, zero GPU). Across all `500` questions of the untouched `LongMemEval_S` benchmark (`~57.5M` haystack tokens), Aeterna V5 achieves **`100.00%` Session `Recall@Any` (`470/470`)**, **`99.15%` `Recall@All` (`466/470`)**, **`100.00%` Abstention Accuracy (`30/30`)**, and **`97.00%` Overall End-to-End QA Accuracy (`485/500`)** under the unmodified official `gpt-4o-2024-08-06` judge (**`97.20%`, `486/500`** under `gemini-3.8-flash`). Using a low-cost reader (`gemini-3-flash-preview`, `US$ 11.51` total QA cost), the exact same local index achieves **`90.80%` (`454/500`)** under `gpt-4o-2024-08-06`.

---

## 1. Closed-Core System Boundary & Operational Guarantees

**Aeterna V5** is a commercial closed-core native Rust agent runtime and local memory engine. Internal indexing schemas, temporal state-resolution rules, ranking weights, and context-assembly algorithms are proprietary trade secrets of **Aeterna**. Across all benchmark evaluations, the engine operates under four externally verifiable guarantees:

1. **Zero-Cost Offline Local Ingestion (`US$ 0.00`):** Historical chat sessions are ingested 100% locally on CPU (`Intel Core i5`, zero GPU, zero vector database, zero cloud embedding or LLM calls at write time) into an isolated local SQLite vault.
2. **Temporal State Consistency:** Multi-session state updates and historical timelines are resolved locally on CPU without discarding raw conversational provenance.
3. **Deterministic Local Retrieval:** Relevant conversational evidence is retrieved directly from the local vault with zero external network calls during indexing or search.
4. **Model-Agnostic Reader Delivery:** The exact same local Rust memory index serves any downstream LLM reader (`gemini-3-flash-preview` Economy Tier or `gemini-4-carbon` Flagship Tier), isolating memory retrieval quality from reader reasoning capacity.

---

## 2. Experimental Rigor & Isolation Protocol

1. **Physical Per-Question Sandbox Isolation:** Every question creates a fresh temporary directory containing an empty SQLite vault, executes ingestion and QA, and deletes the directory immediately upon completion. Cross-question contamination is physically impossible.
2. **Strict Zero-Oracle Boundary:** Neither `question`, `answer`, `question_type`, nor `answer_session_ids` is ever passed to the ingestion pipeline. `answer_session_ids` is inspected strictly post-hoc for retrieval recall auditing.
3. **Unmodified Official Grading (`xiaowu0162/LongMemEval`):** Hypotheses (`{"question_id", "hypothesis"}`) are evaluated verbatim by `official_evaluate_qa.py` (`temperature = 0`, `max_tokens = 10`) across two independent model families (`gpt-4o-2024-08-06` and `gemini-3.8-flash`).

---

## 3. Error Analysis (`Carbon HIGH` — All `15` Misses Under `GPT-4o`)

A critical diagnostic finding is that **0 out of 15 misses (`0.0%`) were caused by retrieval misses**: `recall_all_hit` was `true` across **all 15 missed questions** (`100%` of gold sessions were present in the retrieved context). Residual errors fall into three narrow reader-side categories:
1. **Strict Calendar Boundary Interpretation (`multi-session` / `temporal-reasoning`):** E.g., in `7024f17c` (*"How many hours of jogging and yoga did I do last week?"* on Tuesday, May 30, 2023), Aeterna retrieved all 3 gold sessions and explicitly noted the `0.5-hour` jog on Saturday, May 20, 2023, but classified May 20 as 10 days prior (*the week before last week*) rather than *"last week"* (`gold_answer = "0.5 hours"`).
2. **Conservative Abstention on Implicit Mentions (`single-session-user` / `multi-session`):** Cases where the reader required explicit confirmation (e.g., exact brand vs. product description) and answered conservatively.
3. **Generation Budget Exhaustion (`1 / 500`, `gpt4_731e37d7`):** One 4-session arithmetic aggregation exhausted output budget during deep verification and fell back to abstention despite `4/4` gold sessions retrieved.

---

## 4. Reproducibility Artifacts

All `500` detailed traces, raw hypotheses, official `gpt-4o-2024-08-06` judgements, and cryptographic SHA-256 checksums are provided in `results/` and verified offline in `< 2 seconds` via `python verify_dual_judge.py`.
