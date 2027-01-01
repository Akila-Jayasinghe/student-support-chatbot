# Riya: a student support chatbot

Riya answers questions from undergraduates about studies, exams, money, life at
KDU and how they feel. It combines three things:

- **Ollama** runs the language model `gemma3:4b` on your own computer.
- **RAG** finds passages in 20 documents, and every answer shows its sources.
- **An agent ontology** (OWL with SWRL rules) recognises the student's concern,
  chooses the agent role and recommends documents and people to contact.

It understands English, Sinhala and Tamil.

> [!IMPORTANT]
> This is a student coursework project. It is not an official service of General
> Sir John Kotelawala Defence University (KDU), and it is not a counsellor. If you
> need help in Sri Lanka now, call or text **1926**, call **1333**, or call **119**
> in immediate danger.

![The start page with the character Riya](docs/figures/E1a_home.png)

## How a reply is made

```mermaid
flowchart TD
    A[Message] --> B{Greeting, or a question about Riya?}
    B -- yes --> C[Fixed introduction]
    B -- no --> D{Sign of a crisis?}
    D -- yes --> E[Fixed reply with real helplines]
    D -- no --> F[Ontology: concern, severity, agent role]
    F --> G[FAISS search: three best passages]
    G --> H[gemma3:4b writes an answer from the passages]
    H --> I[Answer with sources and people to contact]
```

- The crisis check runs before every answer, also when the ontology is switched
  off. The language model never writes the crisis reply.
- If no passage answers the question, Riya says so and does not guess.
- Sinhala and Tamil messages are translated on your computer with NLLB-200. The
  English answer can be opened beside the translation.

## Install

The commands are for Windows PowerShell. You need about 10 GB of free space and an
internet connection for the installation. A graphics card is not required, but
without one an answer can take 20 seconds or more.

1. Install [Python 3.12](https://www.python.org/downloads/),
   [Git](https://git-scm.com/downloads) and [Ollama](https://ollama.com/download).

2. Get the project and its packages:

   ```powershell
   git clone https://github.com/Akila-Jayasinghe/student-support-chatbot.git
   cd student-support-chatbot
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

   If PowerShell does not allow `Activate.ps1`, run
   `Set-ExecutionPolicy -Scope Process Bypass` and try that line again.

3. Download the three models:

   ```powershell
   ollama pull gemma3:4b
   hf download intfloat/multilingual-e5-small --exclude "onnx/*" --exclude "openvino/*"
   hf download facebook/nllb-200-distilled-600M
   ```

4. Build the search index, and check that everything is ready:

   ```powershell
   $env:PYTHONUTF8 = 1
   python -m src.ingest
   python check_setup.py
   ```

   The last line should be `Ready. Start the chatbot with: python app.py`.

Java does not have to be installed. The package `jdk4py` brings the version that
the Pellet reasoner needs.

## Use

```powershell
python app.py
```

The page opens at <http://localhost:8000>. Press Ctrl+C in the terminal to stop.
All models run on your computer.

Try these:

| Message | What it shows |
|---|---|
| `What grade do I need to pass a module?` | An answer with its source |
| `I have no energy and nothing interests me now.` | A concern with people to contact. Switch the ontology off in Settings and ask again |
| `What will the hostel fee be next year?` | Riya does not guess |
| `විභාගයක් ලියන්න පැමිණීම කීයක් ඕනද?` | A Sinhala question |
| `Hi Riya, are you a real person?` | The introduction |

**Settings** has a switch for the ontology and a switch that shows every decision
behind a reply.

## Tests

The 23 test questions were kept apart from the practice questions that were used
for tuning. [evaluation/SCORING.md](evaluation/SCORING.md) explains the scores.

The first test run asked 12 questions twice, with the ontology on and off:

| Measure | Ontology on | Ontology off |
|---|---|---|
| Correctness (0 to 2) | 1.92 | 1.58 |
| Precision@3 | 0.83 | 0.56 |
| Right source found | 11 of 12 | 9 of 12 |

One person scored the replies, and the set is small, so this is a first result and
not a general proof. A second run, after fixes for three questions, is saved
separately. All replies and scores are in [evaluation/results](evaluation/results).

```powershell
python -m evaluation.run_tests --run my_run     # ask all test questions
python -m evaluation.score_tests --run my_run   # score the replies on a page
python -m evaluation.summarise --run my_run     # show the totals
python -m evaluation.check_matching             # concerns and crisis check
python -m evaluation.check_languages            # Sinhala and Tamil
python -m evaluation.check_name                 # the name and the introduction
```

## Folders

| Path | Content |
|---|---|
| `app.py`, `web/` | The web server and the page |
| `src/pipeline.py` | Joins all steps. Start here to read the code |
| `src/` | Safety, concerns, search, answers, translation and settings (`config.py`) |
| `ontology/` | The ontology, its rules and the CSV files it is built from |
| `data/documents/`, `data/sources.csv` | The documents, with publisher, link, date and label |
| `evaluation/` | Questions, test scripts and results |

After a change in `data/documents`, run `python -m src.ingest` again. After a
change in the CSV files in `ontology`, run `python -m ontology.build_ontology`.

## Limits

- The crisis check can miss a message or raise a false alarm.
- The model can leave out a condition or give a different reply to the same
  question. Open the source and check important rules with your faculty.
- Some KDU rules apply only to certain intakes, and rules can change after the
  date in `data/sources.csv`.
- The Tamil texts were not checked by a Tamil speaker.
- The page was not tested with other students, and only this computer can open it.

## Privacy

Messages stay on your computer and are not saved. All test messages are fictional,
and no student record is used.

## Documents and labels

| Label | Number | Meaning |
|---|---|---|
| KDU official | 11 | Summaries of documents that KDU published. The originals are linked and not copied |
| Public guidance | 4 | Summaries of advice from other public organisations |
| Synthetic sample | 5 | Written for this project. Their services and contacts are **invented** |

## Credits and licences

- Models: `gemma3:4b` (Gemma Terms of Use), `intfloat/multilingual-e5-small`
  (MIT) and `facebook/nllb-200-distilled-600M` (CC BY-NC 4.0, non-commercial use
  only).
- Font Nunito (SIL Open Font License) and Lucide icons (ISC licence). The full
  texts are in [web/licences.txt](web/licences.txt).
- Main libraries: Starlette, Uvicorn, Ollama, Sentence Transformers, Transformers,
  FAISS, Owlready2 with Pellet, and pypdf.
- The use of an ontology with a language model and of rules that route work to
  agent roles follows ideas from the NLP and CSAT labs of the course.
- AI tools helped to make this project. See [AI_USE.md](AI_USE.md).
