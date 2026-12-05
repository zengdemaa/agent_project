from app.langchain_rag.documents import load_markdown_document
from app.langchain_rag.splitters import split_documents


def main():
    documents = load_markdown_document()
    chunks = split_documents(documents)

    print("documents count:", len(documents))
    print("chunks count:", len(chunks))
    print("=" * 80)

    for chunk in chunks:
        print("metadata:", chunk.metadata)
        print("content:")
        print(chunk.page_content[:300])
        print("=" * 80)


if __name__ == "__main__":
    main()