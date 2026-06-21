# TakeMeter – planning.md

## Community: 
I chose r/ClaudeCode because Claude Code is a hot topic nowadays, and I'm also interested to learn more about it. It fits well within the scope of this classification task because anyone who would like to join the claude code community should be able to distinguish between what is good information and sloppy input. Discourse varies between positive/negative opinions, personal experiences/biases, and many comments provide real data.

## Labels: 
- `analysis`: the post makes a structured argument backed by statistics, historical comparison, or tactical observation. Evidence is specific and verifiable.
    - **Example 1:**
        "HTML is a good landing surface for humans because it can communicate space, color, scale. MD is better than txt for human ingestion, but only because it adds hierarchy. AI on the other hand can ingest all pretty well, apparently with a preference for truly structured data. So you spend more tokens to make the artifact more accessible"
    - **Example 2:** 
        "Benchmarks consistently underpredict Fable's advantage on tasks requiring multi-document synthesis. The gap shows up in practice much more than the numbers suggest."

- `hot_take`: a bold, confident opinion stated without supporting evidence. The claim might be true, but the post asserts rather than argues.
    - **Example 1:** 
        "Token pricing will be free in 3 years. The value is in the API wrapper."
    - **Example 2:** 
        "AI didn't kill OOP. It just replaced inheritance with 17 utility files and a prayer"

## Hard edge cases: 
- `analysis`:
    - **Bad Example:** 
        "Between the cost, data retention, slow speed, guardrails, and me having 15 years of experience… it’s a non starter."
        Although this comment mentions several items to test against, it fails to mention how those combined drawbacks contribute to the fact that "it" is a non starter. It also fails to mention metrics to back this claim, and the ultimate message of "it" being a non starter is subjective. So this is actually a `hot_take`. During annotation, I will look for more concrete and verifiabl data.

- `hot_take`:
    - **Bad Example:**
        "Use graphify. It parses my codebase faster."
        Although this comment is short and shows little detail, we can measure the time it takes for the AI agent to understand the user's codebase and the user speaks from personal experience. So this is actually an `analysis`. During annotation, when a comment seems like a `hot_take` due to its length, I will look at overall message.

## Data collection plan: 
I will manually collect 100 examples from r/ClaudeCode per label. If a label is underrepresented after 200 examples, I will make collect more examples from the underrepresented labels before moving on. A heavily imbalanced dataset will produce a model that predicts the majority class most of the time.

## Evaluation metrics: 
I will use accuracy, per-class precision, recall, and F1-score, plus a confusion matrix and training/validation loss curves.

Accuracy alone is insufficient because a model that learns to favor one label can still score well if the dataset is even slightly imbalanced. Per-class precision and recall expose that failure: precision shows how often the model's positive predictions are correct, and recall shows how many true instances of each label it actually catches. F1 combines both into one score that punishes lopsided models. For this task, misclassifying a `hot_take` as `analysis` is the more harmful error — a user trusting mislabeled content gets bad signal — so I will pay particular attention to `analysis` recall. The confusion matrix makes these error patterns visible at a glance. Loss curves on training vs. validation confirm whether the model is generalizing or just memorizing.

## Definition of success: 
<!-- What performance would make this classifier genuinely useful? What would you accept as "good enough" for deployment in a real community tool? -->
A genuinely useful classifier needs F1 ≥ 0.75 on both labels. Below that threshold, enough misclassifications slip through that the label loses meaning to a reader. For deployment in a real community tool I would require: (1) fine-tuned model beats the zero-shot baseline by at least 10 F1 points on the test set, confirming fine-tuning actually learned task-specific signal; (2) `analysis` recall ≥ 0.75, so that substantive posts are reliably surfaced rather than buried; (3) validation loss converging without significant divergence from training loss, confirming the model generalizes rather than memorizes the training annotations. If the fine-tuned model cannot clear these bars, the annotation scheme or label boundary definitions need revision before deployment.

## AI Tool Plan

### Label stress-testing

Five posts that sit at the `analysis` / `hot_take` boundary. Each could plausibly be either label; the annotation note explains which way to break the tie and why.

1. "I've used Cursor, Copilot, and Windsurf on the same mid-size TypeScript repo. Claude Code was the only one that held the full call graph in mind across a 3-file refactor without losing the thread. The others started hallucinating imports by file three."
   - *Leans:* `analysis` — specific comparative claim (3 tools, same repo, same task), observable behavior cited. No hard numbers, but the evidence is concrete and reproducible in principle. Label `analysis` if the comparison is operational; label `hot_take` if the "moat" framing dominates.

2. "Six months ago I was writing 200-word system prompts to get reliable tool-use out of Sonnet. Now the same tasks work with two sentences. The model is eating the prompt engineering job."
   - *Leans:* `hot_take` — personal observation, no public benchmark, no controlled comparison. The "six months ago" anchor feels specific but is unverifiable. Label `hot_take` unless the user cites a source or repeats the test across models.

3. "When inference is fast enough, chain-of-thought prompting becomes unnecessary — the model can just run multiple drafts in parallel in the time it used to spend on one scratchpad. We're already seeing this with speculative decoding on Haiku."
   - *Leans:* `hot_take` — speculative decoding mention gives a technical anchor, but the causal claim (latency kills CoT) is asserted, not measured. Label `analysis` only if the post also cites latency numbers or a paper; otherwise `hot_take`.

4. "Repos where every file is under 300 lines and has a single clear purpose work noticeably better with AI pair programming. I tracked this across 4 projects over two months — tight modules produced fewer mid-session hallucinations than sprawling files."
   - *Leans:* `analysis` — personal longitudinal tracking (4 projects, 2 months) with a directional metric (hallucination rate vs. file size). Thin but structured. Label `analysis` if the metric is operationally defined; `hot_take` if "noticeably better" is the only measure offered.

5. "Every 'agent' framework I've used collapses to: call LLM → parse output → run tool → repeat. That's a REPL with extra steps and 10× the token spend. The abstraction doesn't add value; it just obscures the control flow."
   - *Leans:* `hot_take` — the "every framework I've used" qualifier gestures at evidence but names nothing. The REPL analogy is clever but unfalsifiable as stated. Label `analysis` only if specific frameworks and token cost comparisons are cited; otherwise `hot_take`.

### Annotation assistance
I will not use an LLM to pre-label a batch of examples before reviewing them to ensure highest success.

### Failure analysis
- The AI Prompt Plan: I will pass a CSV of all misclassified rows (Text, True Label, Predicted Label) to an LLM with the prompt: "Identify the top 3 linguistic or structural patterns causing the model to confuse analysis and hot_take."

- What I'll Look For: I will look for token bias (e.g., specific player names, slang, or punctuation triggering a false label) and length bias (e.g., shorter posts defaulting to hot_take).

- How I'll Verify: I will manually spot-check 3–5 matching examples in the notebook to confirm the text matches the AI's logic, and run simple programmatic filters (like calculating average string length or keyword frequency across errors) to quantitatively validate the patterns.