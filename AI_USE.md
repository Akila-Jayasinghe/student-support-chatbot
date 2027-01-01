# How AI was used in this project

AI tools are allowed in this coursework. This page says what they did and what I
did, so that nobody has to guess.

## Tools

| Tool | Used for |
|---|---|
| Claude (Anthropic) | Planning, code, texts, drawings, tests on a copy, and drafts of my notes |
| ChatGPT (OpenAI) | A check of the Tamil crisis reply, other Tamil texts, and reading the Tamil test reply |

## What I did and what Claude did

| Part | Me | Claude |
|---|---|---|
| Plan | Decided the scope and drafted the plan and reviewed suggested changes by Claude | Wrote the project plan and step by step guide into a .md file |
| KDU and public documents | Downloaded the original PDFs and ran the document checks | Helped to find them and drafted the summaries |
| Synthetic documents | Reviewed them | Wrote the five sample guides |
| Ontology | Added the sleep problems concern, reviewed and ran it | Drafted the classes, concerns, synonyms and rules |
| Code | Resolved macro level errors, reviewed it, ran it and made the commits | Drafted codes and tried it on a copy |
| Web page and character | Rejected two designs, asked for the KDU scene, and chose the name and the look of Riya | Designed and drew them |
| Sinhala and Tamil | Checked the Sinhala and English | Drafted the texts and the glossary |
| Questions | Reviewed them and added some of my own | Drafted the test and practice questions |
| Testing | Ran the tests on my computer and scored the replies | Wrote the test scripts. Claude ran practice questions on a copy |
| Fixes after the first test | Applied them and repeated the tests | Drafted and tried the changes |

## Risks and how they were handled

- **AI text can be wrong.** The summaries were compared with the original
  documents, and each one links to its source in `data/sources.csv`.
- **AI can write tests that suit its own code.** The expected answers were written
  before the search, ontology and model code, and the test questions were not used
  for tuning. Three of them were used later to find the causes of mistakes, and the
  second run is reported separately for this reason.
- **No Tamil speaker checked the Tamil.** It was checked only with AI tools, so
  mistakes may remain. A Tamil speaker should check it before real use.

## AI inside the chatbot

The chatbot also uses AI models: `gemma3:4b` writes answers and helps to classify
messages, `multilingual-e5-small` compares texts, and NLLB-200 translates. They run
on the user's computer. The crisis reply and the introduction are fixed texts.
