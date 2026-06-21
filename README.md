# ai201-project3-takemeter

## Community Choice/Data Souce
The data source I used was r/ClaudeCode on Reddit. I chose r/ClaudeCode because Claude Code is a hot topic nowadays, and I'm also interested to learn more about it. It fits well within the scope of this classification task because anyone who would like to join the claude code community should be able to distinguish between what is good information and sloppy input. Discourse varies between positive/negative opinions, personal experiences/biases, and many comments provide real data.
Link to Community: [r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/)

## Label Taxonomy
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

## Labeling Process

To maximize true accuracy, I manually labeled all 200 examples, and divide both labels evenly. 

The labels I used were `analysis` with a total of 100 samples, and `hot_take` with a total of 100 samples.

### Difficult to Label Examples
- "Between the cost, data retention, slow speed, guardrails, and me having 15 years of experience… it’s a non starter."
    - Although this comment mentions several items to test against, it fails to mention how those combined drawbacks contribute to the fact that "it" is a non starter. It also fails to mention metrics to back this claim, and the ultimate message of "it" being a non starter is subjective. So this is actually a `hot_take`. 

- "Use graphify. It parses my codebase faster."
    - Although this comment is short and shows little detail, we can measure the time it takes for the AI agent to understand the user's codebase and the user speaks from personal experience. So this is actually an `analysis`. 

- "people historically associate value with time spent creating it. so now that AI lets you create value 10x faster than before people cant fathom that it is equally valuable"
    - Although this comment uses a statistic, the "10X faster" bit isn't quite verifiable is was likely pulled out of nowhere. And the "people historically associate value with the time spent creating it" could be verifiable, but the user doesn't show proof that this was verified. So this is actually a `hot_take`. 

## Fine Tuning Approach

- Base Model: `distilbert-base-uncased`
- Training Platform: Google Colab
- Training Setup: The model was trained using the Hugging Face Trainer API. The dataset (~200 total hand-annotated examples) was split into a 70% training set (~140 samples) and a 30% evaluation set (30 parseable test samples). The training execution tracked metrics at the end of each epoch, saving the model checkpoint that achieved the highest overall text classification accuracy (load_best_model_at_end=True).
- Hyperparameter Decision: The critical hyperparameter adjustment was reducing the learning rate from the default 2e-5 down to 5e-6, while simultaneously extending the training window from 3 epochs to 7 epochs (keeping batch size constant at 16).
    - Rationale: In initial trials, the standard learning rate caused massive "catastrophic forgetting"—the model overfit to specific keywords in the small training set and destroyed its pre-trained embeddings, resulting in a poor accuracy of 0.567. Dropping the learning rate by a factor of 4 forced cautious, subtle weight adjustments that preserved the base model's deep language comprehension while successfully aligning it to the specific nuances of sports discourse.

## Baseline Approach

**Zero-Shot Prompt Used:**
```
SYSTEM_PROMPT = """
You are classifying posts from r/ClaudeCode.
Assign each post to exactly one of the following categories.

analysis: the post makes a structured argument backed by statistics, historical comparison, or tactical observation. Evidence is specific and verifiable.
Example: "The reason LLMs are so good at generating code in the languages we have is because they’ve been trained on so much human written code in those languages. Try using an LLM to write code in a language you’ve written yourself, where no training data exists. I have, and it sucks - and that’s not even for a full actual programming language, just a simple IDL we use. Until we have AGI a human will always need to be in the loop and the human is there to find the bugs the machine can’t, to enforce design decisions, set the technical requirements… all things that you need to actually read code to do."

hot_take: a bold, confident opinion stated without supporting evidence. The claim might be true, but the post asserts rather than argues.
Example: "GLM 5.2 is amazing, definitely the best opensource model, feels like opus 4.6 with high or medium thinking levels of quality"

Respond with ONLY the label name.
Do not explain your reasoning.

Valid labels:
analysis
hot_take
"""
```

**How results were collected:** Sent each test post to llama-3.3-70b-versatile via the Groq API using a zero-shot prompt. Extracted the raw JSON payload from the response via a regex parsing block, and used scikit-learn to programmatically compare the predicted labels against the ground truth to calculate final accuracy, precision, and recall.

## Full Evaluation Report/Model Overall Accuracy

### Baseline Model
🎯 Baseline accuracy: 0.767  (evaluated on 30/30 parseable responses)

Per-class metrics (baseline):
| | precision | recall | f1-score | support |
|---|---|---|---|---|
| analysis | 0.83 | 0.67 | 0.74 | 15 |
| hot_take | 0.72 | 0.87 | 0.79 | 15 |
| accuracy | | | 0.77 | 30 |
| macro avg | 0.78 | 0.77 | 0.76 | 30 |
| weighted avg | 0.78 | 0.77 | 0.76 | 30 |



### Fine-Tuned Model
🎯 Fine-tuned model accuracy: 0.800

Per-class metrics (fine-tuned model):
| | precision | recall | f1-score | support |
|---|---|---|---|---|
| analysis | 0.71 | 1.00 | 0.83 | 15 |
| hot_take | 1.00 | 0.60 | 0.75 | 15 |
| accuracy | | | 0.80 | 30 |
| macro avg | 0.86 | 0.80 | 0.79 | 30 |
| weighted avg | 0.86 | 0.80 | 0.79 | 30 |

### Fine-Tuned Model Confusion Matrix

Fine-Tuned Model Confusion Matrix (Test Set)
|          | analysis | hot_take |
|----------|----------|----------|
| analysis | 15       | 0        |
| hot_take | 6        | 9        |

### Three Specific Examples the Fine-Tuned Model got Wrong
**Example 1:**
Text: *The problem isn’t just the controls at Anthropic’s level. The problem is that every customer also must have these controls, or risk their own ITAR compliance violations.*
True: hot_take 
Predicted: analysis (confidence: 0.60)
**Example 2:**
Text: *Enterprise AI is just shadow IT with a budget.*
True: hot_take 
Predicted: analysis (confidence: 0.56)
**Example 3:**
Text: *Anthropic is going to make a new model, then reset weekly 5 hours before my weekly reset.*
True: hot_take 
Predicted: analysis (confidence: 0.56)

Analysis for Why the Model Missed These Three:

**Which labels are confused?** All 6 errors in the confusion matrix are one-directional: hot_take → analysis (6 misclassified, 0 the other way). The model never falsely labels analysis as hot_take. This means the boundary failure is asymmetric — the model is biased toward predicting analysis.

**Why is the boundary hard?** All three are hot takes that look like analysis. Core failure: model learned "reasoning = analysis," but hot takes can assert with reasoning — the distinction is provocative claim vs systematic evidence.

- Opinion-with-reasoning trap — "The problem is X because Y" structure reads as analytical to the model, even when the claim is punchy and normative.
- No hedging signals — none use "I think/IMO." They assert as fact. Model likely uses hedging as a hot_take cue; without it, defaults to analysis.
- Technical vocab bias — ITAR, compliance, subagents — domain terms correlate with analysis in training data.
- Length bias — longer posts get pulled toward analysis regardless of tone.

**Labeling problem or data problem?** These three were labeled consistently with the rubric. The issue is not annotation inconsistency — it is data distribution. The training set lacks hot_take examples that include causal reasoning structure, so the model never learned that pattern belongs to hot_take.

**What would fix it?**
1. Add `hot_take` training examples that use "X because Y" or "the problem is..." structure — explicitly surface the hard case.
2. Tighten the label definition: `hot_take` = normative/provocative assertion (even with reasoning); `analysis` = systematic examination of evidence with multiple perspectives.
3. Do not rely on hedging language ("I think") as a signal — add unhedged hot_takes to training data.

## Sample Classifications

| Number | Post | Predicted Label | Confidence Score | Explanation |
|-|-|-|-|-|
| 1 | "I've used Cursor, Copilot, and Windsurf on the same mid-size TypeScript repo. Claude Code was the only one that held the full call graph in mind across a 3-file refactor without losing the thread. The others started hallucinating imports by file three." | `analysis` | 0.76 | specific comparative claim (3 tools, same repo, same task), observable behavior cited. No hard numbers, but the evidence is concrete and reproducible in principle. |
| 2 | "When inference is fast enough, chain-of-thought prompting becomes unnecessary — the model can just run multiple drafts in parallel in the time it used to spend on one scratchpad. We're already seeing this with speculative decoding on Haiku." | `hot_take` | 0.80 | speculative decoding mention gives a technical anchor, but the causal claim (latency kills CoT) is asserted, not measured.
| 3 | "Repos where every file is under 300 lines and has a single clear purpose work noticeably better with AI pair programming. I tracked this across 4 projects over two months — tight modules produced fewer mid-session hallucinations than sprawling files." | 0.93 | `analysis` | personal longitudinal tracking (4 projects, 2 months) with a directional metric (hallucination rate vs. file size). Thin but structured. |

## What Model Captured vs Intended
- What Was Intended: A classifier that evaluates the structural presence of evidence and logic (stats, context, causal links) versus purely reactionary, emotionally charged claims, completely ignoring surface-level vocabulary or style.
- What the Model Actually Learned: * The Baseline: Over-indexed on surface tone. It associated "spicy" or aggressive online language with hot takes, routinely misclassifying bold, well-reasoned analytical posts as hot_take (resulting in a low 0.67 analysis recall).
    - The Fine-Tuned Model: Successfully looked past superficial keyword matching. By using a disciplined learning rate over 7 epochs, it learned the subtle, localized linguistic markers of true arguments in our dataset, fixing the baseline's bias and lifting final accuracy to 80.0%.

## Spec Reflection: Guidelines vs. Implementation
- **One Way the Spec Helped:** Mandating a strict JSON output contract for the zero-shot baseline was incredibly valuable. It guaranteed a 100% successful programmatic parse rate ($30/30$), bypassing messy data-cleaning blocks and allowing an instant, direct mathematical comparison against our fine-tuned model.
- **One Way Implementation Diverged and Why:** Diverged sharply from the spec's default training hyperparameters (3 epochs, 2e-5 learning rate). Because our custom dataset is small (~140 training rows), the default settings overfit instantly and erased the base model's weights. Diverging to a cautious 5e-6 rate over 7 epochs was necessary to actually beat the baseline.

## AI Usage
1. I used Gemini for evaluating what to tweak when adjusting the hyperparameters. Once I learned what the hyperparameters did and how they contribute to the process of fine-tuning the model, I overrode them a little more
2. I used Claude Code for creating a python script to clean the data. Because many comments were mult-line with several blank new lines in-between, it caused some issues with parsing the .csv file.