"""RepoMind: Streamlit frontend connected to the existing RAG backend."""

import re
import shutil
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

import chromadb
import streamlit as st

from ingestion.github_loader import download_repository, extract_repository
from ingestion.file_filter import get_supported_files
from processing.chunker import chunk_file
from processing.embedder import embed_texts
from processing.vector_store import store_embeddings
from processing.retriever import retrieve_chunks
from processing.generator import generate_answer


@dataclass
class Source:
    file_path: str
    start_line: int
    end_line: int


@dataclass
class Answer:
    text: str
    sources: list[Source] = field(default_factory=list)


ProgressCallback = Callable[[float, str], None]
GITHUB_URL = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/?$")


def _repository_name(repo_url: str) -> str:
    return urlparse(repo_url).path.strip("/").split("/")[-1]


def index_repository(repo_url: str, report: ProgressCallback) -> None:
    """Run the existing download -> extract -> filter -> chunk -> embed -> store pipeline."""
    storage_dir = Path("storage")
    extraction_dir = storage_dir / "repository"
    storage_dir.mkdir(parents=True, exist_ok=True)

    report(0.05, "Preparing repository storage...")
    if extraction_dir.exists():
        shutil.rmtree(extraction_dir)
    extraction_dir.mkdir(parents=True, exist_ok=True)

    report(0.10, "Downloading GitHub repository...")
    download_repository(repo_url)

    report(0.25, "Extracting repository...")
    extract_repository(storage_dir / "repository.zip", extraction_dir)

    repo_name = _repository_name(repo_url)
    candidates = [
        path for path in extraction_dir.iterdir()
        if path.is_dir() and path.name.startswith(repo_name + "-")
    ]
    if not candidates:
        raise FileNotFoundError(
            "Could not find the extracted repository folder. "
            "This project currently downloads the repository's main branch."
        )
    repo_root = candidates[0]

    report(0.35, "Finding supported source files...")
    supported_files = get_supported_files(repo_root)
    if not supported_files:
        raise ValueError("No supported source or documentation files were found.")

    report(0.45, f"Chunking {len(supported_files)} supported files...")
    chunks = []
    for file_path in supported_files:
        chunks.extend(chunk_file(file_path))

    if not chunks:
        raise ValueError("No text chunks were produced from the repository.")

    report(0.60, f"Creating embeddings for {len(chunks)} chunks...")
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_texts(texts, batch_size=32)

    if len(embeddings) != len(chunks):
        raise ValueError(
            f"Embedding count mismatch: got {len(embeddings)} embeddings "
            f"for {len(chunks)} chunks."
        )

    # Replace the previous collection so re-indexing does not reuse chunk IDs.
    report(0.90, "Saving embeddings to ChromaDB...")
    client = chromadb.PersistentClient(path="storage/chroma_db")
    try:
        client.delete_collection(name="repomind")
    except ValueError:
        pass

    store_embeddings(chunks, embeddings)
    report(1.0, f"Indexed {len(supported_files)} files into {len(chunks)} chunks.")


def _source_from_metadata(metadata: dict) -> Source:
    file_path = Path(metadata["file_path"])
    start_offset = int(metadata["start"])
    end_offset = int(metadata["end"])

    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        start_line = content.count("\n", 0, start_offset) + 1
        end_line = content.count("\n", 0, max(start_offset, end_offset - 1)) + 1
    except OSError:
        start_line = 1
        end_line = 1

    # Show a repository-relative path rather than the local storage prefix.
    parts = file_path.parts
    try:
        repository_index = parts.index("repository")
        display_path = Path(*parts[repository_index + 2:])
    except (ValueError, IndexError):
        display_path = file_path

    return Source(
        file_path=display_path.as_posix(),
        start_line=start_line,
        end_line=max(start_line, end_line),
    )


def answer_question(repo_url: str, question: str) -> Answer:
    """Retrieve relevant chunks and generate a grounded answer with Groq."""
    results = retrieve_chunks(question, n_results=5)
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    if not documents:
        return Answer(
            text="I couldn't find relevant repository content for that question.",
            sources=[],
        )

    context_parts = []
    sources = []
    seen_sources = set()

    for document, metadata in zip(documents, metadatas):
        source = _source_from_metadata(metadata)
        context_parts.append(
            f"Source file: {source.file_path}\n"
            f"Relevant code:\n{document}"
        )
        source_key = (source.file_path, source.start_line, source.end_line)
        if source_key not in seen_sources:
            sources.append(source)
            seen_sources.add(source_key)

    context = "\n\n---\n\n".join(context_parts)
    answer_text = generate_answer(question, context)

    return Answer(text=answer_text or "The model returned an empty answer.", sources=sources)


def init_state() -> None:
    st.session_state.setdefault("indexed_url", None)
    st.session_state.setdefault("answer", None)


def render_header() -> None:
    st.title("RepoMind")
    st.markdown("Understand any codebase through natural-language questions.")


def run_indexing(repo_url: str, status_area) -> None:
    st.session_state.indexed_url = None
    st.session_state.answer = None
    bar = status_area.progress(0.0, text="Starting indexing")

    def report(fraction: float, message: str) -> None:
        bar.progress(min(max(fraction, 0.0), 1.0), text=message)

    try:
        index_repository(repo_url, report)
    except Exception as error:
        status_area.error(f"Indexing failed: {error}")
    else:
        st.session_state.indexed_url = repo_url
        status_area.success(f"Successfully indexed {repo_url}")


def render_repository_section() -> None:
    with st.container(border=True):
        st.subheader("Repository")
        with st.form("repository_form", border=False):
            repo_url = st.text_input(
                "GitHub repository URL",
                placeholder="https://github.com/owner/repository",
            ).strip()
            submitted = st.form_submit_button("Index Repository", type="primary")

        status_area = st.empty()
        if submitted:
            if GITHUB_URL.match(repo_url):
                run_indexing(repo_url, status_area)
            else:
                status_area.warning(
                    "Enter a URL like https://github.com/owner/repository"
                )

        if st.session_state.indexed_url:
            st.caption(f"Currently indexed: {st.session_state.indexed_url}")


def run_question(question: str, message_area) -> None:
    st.session_state.answer = None
    try:
        with st.spinner("Searching the codebase and generating an answer..."):
            st.session_state.answer = answer_question(
                st.session_state.indexed_url, question
            )
    except Exception as error:
        message_area.error(f"Could not answer the question: {error}")


def render_question_section() -> None:
    with st.container(border=True):
        st.subheader("Question")
        with st.form("question_form", border=False):
            question = st.text_area(
                "Ask about the indexed repository",
                placeholder="Type your question",
                height=100,
            ).strip()
            submitted = st.form_submit_button("Ask RepoMind", type="primary")

        message_area = st.empty()
        if submitted:
            if not st.session_state.indexed_url:
                message_area.warning("Index a repository before asking.")
            elif not question:
                message_area.warning("Enter a question.")
            else:
                run_question(question, message_area)

        if st.session_state.answer:
            st.markdown(st.session_state.answer.text)
        else:
            st.caption("Answers will appear here.")


def render_sources_section() -> None:
    with st.container(border=True):
        st.subheader("Sources")
        answer = st.session_state.answer
        if answer and answer.sources:
            for source in answer.sources:
                st.code(
                    f"{source.file_path}:{source.start_line}-{source.end_line}",
                    language=None,
                )
        else:
            st.caption("Source files and line references will appear here.")


def main() -> None:
    st.set_page_config(page_title="RepoMind", page_icon="🧠", layout="centered")
    init_state()
    render_header()
    render_repository_section()
    render_question_section()
    render_sources_section()


if __name__ == "__main__":
    main()
