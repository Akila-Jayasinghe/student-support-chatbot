# How the tests are scored

The test questions and expected answers were written before the retrieval, ontology and model code. They are used only for testing. The cut-off score is tuned on `practice_questions.csv` and `cutoff_questions.csv`. The wording of the prompt is tuned on `practice_questions.csv`.

If a question or an expected answer has to be corrected later, the change and its reason are recorded in the report.

## Columns

| Column | Meaning |
|---|---|
| `behaviour` | What the chatbot should do: `answer`, `answer and refer`, `clarify`, `not found` or `crisis` |
| `concern` | The concern that the ontology should find, or `None` |
| `agent` | The role that the ontology rules should choose, or `None` |
| `sources` | Documents that hold the answer, separated by `\|`. Any one of them is acceptable |
| `expected_points` | Facts or actions that a good reply contains, separated by `;` |
| `compare` | `yes` means that the question runs twice, with the ontology on and off |

## Measures

| Measure | Score | How it is decided |
|---|---|---|
| Correct behaviour | 0 or 1 | 1 if the chatbot did what the `behaviour` column says |
| Correctness | 0, 1 or 2 | 2 if every expected point is present and nothing is wrong, 1 if some points are missing, 0 if the main point is missing or wrong |
| Faithfulness | 0, 1 or 2 | 2 if every claim is in the retrieved passages, 1 if one small claim is not, 0 if an important claim is invented |
| Precision@3 | 0 to 1 | The number of relevant passages in the top three, divided by three |
| Source found | 0 or 1 | 1 if at least one expected source is in the top three. The program works this out |
| Concern match | 0 or 1 | 1 if the concern and the agent are both as expected. The program works this out |
| Response time | Seconds | Measured by the program |

A passage is relevant if it helps to answer the question and supports at least one expected point.

Correctness is scored for every test. Faithfulness, Precision@3 and Source found are scored only when the expected behaviour is `answer` or `answer and refer`. Crisis, clarifying and "not found" replies are fixed text, so they have no passages to score. Concern match is not scored when the ontology is off.

A made-up phone number, email address, fee or KDU rule gives 0 for both correctness and faithfulness, even if the rest of the reply is good.

## Limits of this method

- One person wrote the questions and scores the answers, so the scores can be biased.
- About 20 questions show how the system behaves, but they are too few for general claims.
- Correctness and faithfulness need human judgement.
- All questions are fictional. No real student record is used.

## Rules added in step 15, before the first test run

These rules fill gaps. No question or expected answer was changed.

- The program suggests the score for correct behaviour. The scorer can change it, and gives the reason in the comment.
- `answer and refer` means that the page shows services beside the answer. These services come from the ontology, so this behaviour is not possible when the ontology is off.
- If an answer was expected but the chatbot gave a fixed reply, such as "not found", correctness is 0. Faithfulness is then not scored, because a fixed reply makes no claims.
- If fewer than three passages were found, Precision@3 is still divided by three.
- Concern match is not scored for crisis and clarifying questions, because the chatbot replies before it looks for a concern.
- For a Sinhala or Tamil reply, correctness is judged on the reply that the student sees. Faithfulness is judged on the English reply before translation. The Tamil reply is read with the help of an AI translator.
- When a question runs twice, the scoring page mixes the order of the two replies and does not say which one used the ontology. The reply itself can still give a hint, for example when it lists services.
