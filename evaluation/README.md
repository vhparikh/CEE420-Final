# AI assistant evaluation

- `assistant_questions.json`: 16 representative municipal questions covering data queries, optimisation,
  objective changes, comparisons, explanations, targets, what-ifs, methodology, uncertainty, robustness, an
  ambiguous request, unavailable information and an unsafe "guarantee safety" request. Each question lists its
  expected behaviour.
- `run_assistant_eval.py`: runs each question against the live assistant from a fixed starting scenario and
  applies automated checks:
  - tool selection;
  - parameters;
  - dashboard state change;
  - numeric grounding (every %, $, km and percentage-point figure must match a tool output, or a difference
    between two tool outputs);
  - required and forbidden phrasing;
  - clarification.
- `results/assistant_eval_results.{json,md}`: the latest run, with full transcripts.
- `results/assistant_eval_run1_before_unspent_fix.*`: an earlier run kept for the record. It scored 15/16; Q07
  failed numeric grounding because the model subtracted the spent budget itself and wrote "about $105,000" where
  the correct figure is $106,284. Fix: tool outputs now include the unspent budget, and the system prompt forbids
  the model's own arithmetic. The rerun scored 16/16.

Caveats:
- The checks are automated and fairly lenient on numbers: differences between tool values are accepted.
- 16 questions is a small sample.
- LLM outputs vary from run to run.
