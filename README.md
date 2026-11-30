# Aeterna V5 — LongMemEval_S Official Benchmark & Dual-Judge Verification Suite

**97.00% Overall Accuracy (Official `gpt-4o-2024-08-06` Judge) | 97.20% (`gemini-3.8-flash` Judge) | 100.00% Recall@Any | 100.00% Abstention | US$ 0.00 Local SQLite Ingestion**

**Authors & Co-Founders:** Felipe Araujo dos Santos & Jonathan Moreira dos Santos ([felipe.araujo.france@gmail.com](mailto:felipe.araujo.france@gmail.com))

This repository contains the complete, row-by-row auditable hypotheses, retrieval traces, dual-judge evaluations, cryptographic SHA-256 checksums, and verification scripts for **Aeterna V5** on the untouched **LongMemEval_S** benchmark (*Wu et al., ICLR 2025* — `500` questions, `~115,000` tokens per conversational haystack, `~57.5M` total haystack tokens).

---

## 1. Headline Results (Dual-Judge Certified — `500 / 500` Questions)

To eliminate any single-provider judge bias, **both** Aeterna V5 configurations (Economy Tier and Flagship Tier) were graded verbatim using the unmodified official `official_evaluate_qa.py` script (`xiaowu0162/LongMemEval`, `temperature=0`) across **two independent model families**:
1. **Official Paper Judge:** OpenAI `gpt-4o-2024-08-06`
2. **Cross-Family Judge:** Google `gemini-3.8-flash`

| Configuration (Same Local Rust SQLite Memory Engine) | Official **`gpt-4o-2024-08-06`** Judge | **`gemini-3.8-flash`** Judge | Abstention (`_abs`, `GPT-4o`) | Session `Recall@Any` | Ingestion API Cost (`57.5M` tok) | Net QA + Judge API Cost |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aeterna V5 + `gemini-3-flash-preview` (`HIGH`)** *(Economy Tier)* | **`90.80%`** (`454 / 500`) | `90.60%` (`453 / 500`) | `86.67%` (`26 / 30`) | **`99.36%`** (`467 / 470`) | **`US$ 0.00`** | `US$ 11.51` (`$0.023/q`) |
| **Aeterna V5 + `gemini-4-carbon` (`HIGH`)** *(Flagship Tier)* | **`97.00%`** (`485 / 500`) | **`97.20%`** (`486 / 500`) | **`100.00%`** (`30 / 30`) | **`100.00%`** (`470 / 470`) | **`US$ 0.00`** | `US$ 63.77` (`$0.128/q`) |

### Key Architectural Takeaway
Across all `500` questions in the Flagship run:
- **`Recall@Any = 100.00%` (`470 / 470`)** and **`Recall@All = 99.15%` (`466 / 470`)** — achieved **100% offline on a consumer laptop CPU (`Intel Core i5`, zero GPU, zero vector database, zero cloud LLM calls during ingestion)**.
- **Zero errors caused by retrieval failure:** in **100% of incorrect answers** (`15` under `GPT-4o`, `14` under `Gemini 3.8`), Aeterna's Rust memory engine retrieved **every single gold session (`recall_all_hit = true`)**. All residual errors occurred strictly in downstream reader interpretation (e.g., strict calendar-week boundary definitions).

---

## 2. Per-Category Breakdown (`500 / 500` Questions)

| Official Task Category (`N`) | Economy (`Flash 3`) — `GPT-4o` | Flagship (`Carbon`) — **`GPT-4o`** | Flagship (`Carbon`) — `Gemini 3.8` |
| :--- | :---: | :---: | :---: |
| `single-session-assistant` (`56`) | **`100.00%`** (`56/56`) | **`100.00%`** (`56/56`) | **`100.00%`** (`56/56`) |
| `knowledge-update` (`78`) | `96.15%` (`75/78`) | **`98.72%`** (`77/78`) | **`98.72%`** (`77/78`) |
| `single-session-user` (`70`) | `98.57%` (`69/70`) | **`98.57%`** (`69/70`) | `97.14%` (`68/70`) |
| `temporal-reasoning` (`133`) | `90.23%` (`120/133`) | **`98.50%`** (`131/133`) | **`98.50%`** (`131/133`) |
| `multi-session` (`133`) | `81.20%` (`108/133`) | **`93.98%`** (`125/133`) | `93.23%` (`124/133`) |
| `single-session-preference` (`30`) | `86.67%` (`26/30`) | `90.00%` (`27/30`) | **`100.00%`** (`30/30`) |
| **Task-Averaged Accuracy** | **`92.14%`** | **`96.63%`** | **`97.93%`** |
| **Overall Accuracy (`500`)** | **`90.80%`** | **`97.00%`** | **`97.20%`** |

---

## 3. Comparison with Publicly Reported `LongMemEval_S` Systems (2025–2026)

> *Note: LongMemEval does not host a centralized leaderboard; systems below reflect published research papers and vendor engineering reports.*

| System | Reader LLM | Cloud LLM / Vector DB at Ingestion? | Reported `LongMemEval_S` Overall |
| :--- | :--- | :--- | :---: |
| **Aeterna V5 (Flagship)** | `Gemini 4 Carbon` (`HIGH`) | **No (`US$ 0.00` — Local Rust + SQLite Engine on CPU)** | **`97.00%` (`GPT-4o`) / `97.20%` (`Gemini 3.8`)** |
| `ContextStream` | Flagship Reader | Managed Cloud Index | `96.80%` (`484 / 500`, `GPT-4o`) |
| `Agent Zero Memory` | `GPT-5.5` | Cloud LLM + Vector Index | `95.60%` |
| `OMEGA` | `GPT-4.1` | Dedicated Cloud Pipeline | `95.40%` |
| `Mastra Observational` | `GPT-5-mini` | Cloud Observer + Reflector LLM Agents | `94.87%` |
| `Mem0 Managed` | `GPT-5` (`top-200`) | Cloud Graph + Vector Extraction | `94.40%` |
| `CoreSpeed` | `Gemini 3.5 Flash` | Cloud Semantic Indexing | `93.80%` |
| `ByteRover v2.1.5` | `Gemini 3 Flash` | LLM-Curated Context Tree | `92.20% – 92.80%` |
| `Hindsight` | `Gemini 3 Pro` | Heavy LLM Extraction | `91.40%` |
| **Aeterna V5 (Economy)** | `Gemini 3 Flash` (`HIGH`) | **No (`US$ 0.00` — Local Rust + SQLite Engine on CPU)** | **`90.80%` (`GPT-4o`) / `90.60%` (`Gemini 3.8`)** |
| `p-0.io` | Local + Reader | Requires Dedicated GPU (`Single-GPU`) | `88.00%` |
| `Supermemory` | `Gemini 3 Pro` / `GPT-4o` | Cloud Vectors + Extraction | `85.20%` / `81.60%` |
| `Zep` | `GPT-4o` / `GPT-4o-mini` | Cloud Temporal Knowledge Graph | `71.20% – 84.00%` |

---

## 4. Scientific Protocol & Radical Transparency

1. **Zero-Oracle Physical Isolation:** Each of the `500` questions spawns an ephemeral sandbox directory with a fresh SQLite database, ingests **only** `(haystack_session_ids, haystack_dates, haystack_sessions)` with zero access to `question`, `answer`, `question_type`, or `answer_session_ids`, and destroys the sandbox immediately after answering.
2. **Closed-Core Commercial Boundary:**
   - **Zero-Cost Local CPU Ingestion (`US$ 0.00`):** All `~57.5M` haystack tokens are indexed 100% locally on CPU (`Intel Core i5`, zero GPU, zero vector database, zero cloud LLM calls at write time) inside **Aeterna's** proprietary native Rust + SQLite memory engine.
   - **Trade-Secret Protection & Public Auditability:** Internal indexing schemas, temporal state-resolution rules, ranking weights, and context-assembly algorithms remain proprietary to **Aeterna**. Independent verification is guaranteed end-to-end via all `500` raw responses, retrieval recall audits, `SHA-256` checksums, and unmodified `xiaowu0162/LongMemEval` Dual-Judge scripts.
3. **Full Operational Disclosure:**
   - During the final 4 `multi-session` questions of the `Carbon` run (`497..500`), HTTP transport was switched from blocking `:generateContent` to SSE `:streamGenerateContent?alt=sse` (`includeThoughts: true`) solely to prevent 240-second idle TCP socket timeouts during deep reasoning; model, system prompt, retrieval engine, dataset, and judge remained 100% identical.
   - Reported `US$ 63.77` reflects the exact token cost of the `500` evaluated questions saved in `_detailed.jsonl` (excluding `~US$ 6–8` of aborted pre-SSE socket timeouts).

---

## 5. Instant Offline Audit & Re-Verification (`< 2 seconds`)

Anyone can verify all checksums, inspect all `500` responses, and recompute every metric offline:

```bash
python verify_dual_judge.py
```

To independently re-run the official `xiaowu0162/LongMemEval` `GPT-4o` judge from scratch:

```bash
OPENAI_API_KEY=sk-... python -X utf8 official_evaluate_qa.py gpt-4o \
  results/longmemeval_s_500_carbon_v5_high_hypotheses.jsonl \
  path/to/longmemeval_s_cleaned.json
```

---

## 6. Contact, Enterprise Pilots & Investor Inquiries

**Aeterna** ships as a native **Rust agent runtime & zero-cost local memory engine** across a Desktop Workbench (Windows/macOS/Linux), VS Code extension, CLI, and automated `/ship` blind auditor on a Zero-Data-Access BYOK architecture.

- **Co-Founders:** Felipe Araujo dos Santos & Jonathan Moreira dos Santos
- **Direct Contact (Pilots, Research & Venture Inquiries):** [felipe.araujo.france@gmail.com](mailto:felipe.araujo.france@gmail.com)
- **GitHub:** [@feh2021](https://github.com/feh2021)

### Citation
```bibtex
@misc{santos2026aeternav5,
  title   = {Aeterna V5: Zero-Cost Local Rust Memory Evaluation on LongMemEval_S},
  author  = {Felipe Araujo dos Santos and Jonathan Moreira dos Santos},
  year    = {2026},
  url     = {https://github.com/feh2021/aeterna-longmemeval-benchmark}
}
```
