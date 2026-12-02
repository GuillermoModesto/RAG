*This project has been created as part of the 42 curriculum by guantino.*

# RAG against the machine — Will you answer my questions?

## Description

A Retrieval-Augmented Generation (RAG) system that answers questions about the
vLLM codebase (`data/raw/vllm-0.10.1/`). It indexes the repository into small
chunks, retrieves the most relevant source locations for a question with a
lexical ranking method (BM25), and uses Qwen3-0.6B to generate an answer grounded
in those sources.

Each retrieved source is a location — a `file_path` plus a character range
(`first_character_index`, `last_character_index`) — and retrieval quality is
measured with recall@k against reference sources: at least 80% recall@5 on docs
questions and 50% on code questions.

## Instructions

```bash
make install                                  # uv sync — creates .venv and installs dependencies
make run ARGS="index --max_chunk_size 2000"   # (planned) build the index under data/processed/
make lint                                     # flake8 + mypy with the required flags
make clean                                    # remove caches (keeps uv.lock)
```

The vLLM corpus must be placed at `data/raw/vllm-0.10.1/` and the question
datasets under `data/datasets/{UnansweredQuestions,AnsweredQuestions}/`.
`data/raw/`, `data/processed/` and `data/output/` are not committed.

## System architecture
TODO

## Chunking strategy
TODO

## Retrieval method
TODO

## Performance analysis
TODO

## Design decisions
TODO

## Challenges faced
TODO

## Example usage
TODO

## Resources
TODO

---

## Development log

A running record of progress, newest first. *(Working aid; trim before final
submission if desired.)*

### Phase 2 — chunking *(in progress)*

- Split every file into chunks of at most `max_chunk_size` characters, with two
  strategies (Python code, Markdown/text), each chunk keeping its exact location
  in the original file.
- **Done — `Chunk` model** (`source: MinimalSource` + `text`), with the golden
  rule `chunk.text == content[first:last]`.
- **In progress — `src/chunking.py` packer.** Strategies only propose natural
  split points; a shared `pack_spans` cuts over-long spans at line ends and
  merges small consecutive ones, never exceeding `max_size`.

### Phase 1 — data models and I/O *(done)*

- **Done — `src/models.py`.** The eight pydantic models from the subject:
  `MinimalSource` (a file + character span), `UnansweredQuestion` (id
  auto-generated with `Field(default_factory=...)` when missing),
  `AnsweredQuestion` (inherits and adds `sources` + `answer`), `RagDataset`
  (`list[AnsweredQuestion | UnansweredQuestion]`), `MinimalSearchResults`,
  `MinimalAnswer`, `StudentSearchResults`, `StudentSearchResultsAndAnswer`.
  Verified: both public datasets load (99 code questions) and the union picks
  `AnsweredQuestion` for the answered file and `UnansweredQuestion` for the
  unanswered one.
  - *Why first:* they are the shared vocabulary of the pipeline; every stage
    builds or consumes these shapes.
  - *Why no `extra="forbid"`:* the answered datasets carry extra fields
    (`difficulty`, `is_valid`) that must be ignored, not rejected.
  - *Why locations, not text:* the moulinette scores a hit when a retrieved
    source is in the same file and overlaps the reference span, and the
    reference sources are themselves locations. Text is recovered with
    `file.read()[first:last]` when needed.
- **Done — `src/loaders.py`.** A custom `InputError`, a shared `_read_json`
  (missing/unreadable file, non-UTF-8 bytes, invalid JSON) and two loaders validated with
  pydantic: `load_dataset` (questions, for `search_dataset` and `evaluate`) and
  `load_search_results` (the output of `search_dataset`, which is the input of
  `answer_dataset`). Verified: a valid dataset loads (100 docs questions); a
  missing file, a directory, binary garbage and malformed JSON each produce a
  clear message with no traceback.
- **Done — `src/writer.py`.** `save_model` writes any pydantic model as
  indented JSON (`model_dump_json`), creating the output directory if needed.
  One function serves both output files because both models are `BaseModel`s.
  - *Why the pipeline is split into files:* each command does one job and
    leaves its result on disk for the next one (index → search_dataset →
    moulinette → answer_dataset). That lets the moulinette score retrieval
    alone, keeps retrieval fast (the LLM is slow), and allows re-running one
    stage without redoing the others.

### Phase 0 — scaffolding and environment *(done)*

- `uv` project (`pyproject.toml` with pydantic, fire, tqdm, numpy; dev: flake8,
  mypy, pytest), `Makefile` (install / run / debug / lint / lint-strict / clean /
  fclean; `lint` runs `flake8 .` and `mypy .` with the required flags),
  `.gitignore`, `.flake8` (default flake8 rules, 79 columns; excludes `.venv`
  and `data/`), `.python-version`.
- `.gitignore` excludes the corpus (`data/raw`), generated data
  (`data/processed`, `data/output`), private datasets, model weights and the
  moulinette binary.
- Layout required by the subject: `src/`, `data/raw/`, `data/processed/`,
  `data/datasets/{UnansweredQuestions,AnsweredQuestions}/`, `data/output/`.
- Smoke test: a one-command Python Fire CLI (`hello`) confirmed that `uv`, the
  dependencies, Fire and `python -m src` work. Fire turns plain functions into
  terminal commands: `fire.Fire({"hello": hello})` maps `python -m src hello
  --name RAG` to `hello(name="RAG")` and prints the return value.
- Retrieval method chosen: BM25, implemented by hand. LLM dependencies (torch /
  transformers) deferred to the answer-generation phase.