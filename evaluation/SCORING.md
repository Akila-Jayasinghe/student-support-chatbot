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
