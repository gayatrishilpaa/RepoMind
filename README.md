# RepoMind

**Understand any GitHub codebase through natural-language questions.**

RepoMind is a Retrieval-Augmented Generation (RAG) application that allows users to index public GitHub repositories and ask questions about their code using natural language.

It retrieves relevant code chunks using semantic search and uses a language model to generate answers grounded in the repository.

## Features

- Download and process public GitHub repositories.
- Filter supported source-code and documentation files.
- Split files into overlapping chunks.
- Generate code embeddings using Jina AI.
- Store embeddings and metadata in ChromaDB.
- Retrieve relevant code through semantic search.
- Generate context-aware answers using Groq.
- Display source file references alongside answers.
- Streamlit-based interface.

## Architecture

### Repository indexing

GitHub URL → Download → Extract → File Filtering → Chunking → Embedding → ChromaDB

### Question answering

User Question → Query Embedding → Semantic Retrieval → Context Construction → LLM Generation → Answer with Sources

## Design Choices

| Component | Configuration |
|---|---|
| Chunk size | 1,000 characters |
| Chunk overlap | 200 characters |
| Retrieved chunks | Top 5 |
| Embedding model | `jina-code-embeddings-0.5b` |
| Embedding dimensions | 896 |
| Generation model | `openai/gpt-oss-120b` |
| Vector database | ChromaDB |

**Why these choices?**

- **1,000-character chunks:** Keep individual code passages manageable for retrieval.
- **200-character overlap:** Preserve some context across chunk boundaries.
- **Top 5 retrieval:** Supply a focused set of relevant passages to the language model.
- **Jina Code Embeddings:** Generate code-oriented vector representations for semantic search.
- **Groq:** Provide hosted LLM generation without requiring local model inference.

## Tech Stack

- Python 3.13.17
- Streamlit
- Jina AI Embeddings API
- ChromaDB
- Groq API
- Requests

## Project Structure

```text
repomind/
├── app.py
├── ingestion/
│   ├── github_loader.py
│   └── file_filter.py
├── processing/
│   ├── chunker.py
│   ├── embedder.py
│   ├── vector_store.py
│   ├── retriever.py
│   └── generator.py
├── evaluation/
├── generation/
├── retrieval/
├── storage/
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd repomind
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows PowerShell**
```powershell
venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

RepoMind requires:
- Jina AI API key for embeddings.
- Groq API key for answer generation.

**Windows PowerShell**
```powershell
$env:JINA_API_KEY="your_jina_api_key"
$env:GROQ_API_KEY="your_groq_api_key"
```

**macOS / Linux**
```bash
export JINA_API_KEY="your_jina_api_key"
export GROQ_API_KEY="your_groq_api_key"
```

Never commit API keys to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## How to Use

1. Enter a public GitHub repository URL.
2. Click **Index Repository**.
3. Wait for repository processing to complete.
4. Enter a natural-language question about the codebase.
5. Click **Ask RepoMind**.
6. Read the generated answer and source references.

## Example

**Repository:** `https://github.com/psf/requests`

**Question:** Where is `has_read()` defined, and what does it do?

**Answer:** RepoMind identifies `src/requests/_types.py` as the source file and uses the retrieved code context to explain the function.

## How It Works

RepoMind uses Retrieval-Augmented Generation (RAG).

During indexing, repository files are filtered and divided into overlapping chunks. Jina AI converts these chunks into vector embeddings, which are stored in ChromaDB along with their metadata.

When a user asks a question, RepoMind generates a query embedding and retrieves the most semantically similar code chunks. The retrieved chunks are supplied as context to the Groq language model, which generates an answer based on the available repository content.

## Current Limitations

- Supports public GitHub repositories.
- Repository download currently targets the `main` branch.
- Uses character-based chunking.
- Retrieves a limited number of relevant chunks per question.
- Answer quality depends on the relevance of retrieved context.
- Source line references are derived from chunk character offsets.

## Future Improvements

- Support additional repository branches.
- Improve code-aware chunking.
- Add retrieval evaluation metrics.
- Improve source-line accuracy.
- Support larger repositories and additional file types.