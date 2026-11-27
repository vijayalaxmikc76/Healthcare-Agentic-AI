
from pathlib import Path
from bs4 import BeautifulSoup
from pypdf import PdfReader


# Project document directory
DOCUMENT_DIR = Path(__file__).resolve().parent.parent / "data" / "documents"


# Official source information
SOURCE_URLS = {
    "diabetes.html":
        "https://www.who.int/news-room/fact-sheets/detail/diabetes",

    "hypertension.html":
        "https://www.who.int/news-room/fact-sheets/detail/hypertension",

    "physical_activity.html":
        "https://www.who.int/news-room/fact-sheets/detail/physical-activity"
}


def load_html(file_path):
    """Extract readable text from an HTML document."""

    with open(file_path, "r", encoding="utf-8") as file:
        html_content = file.read()

    soup = BeautifulSoup(html_content, "html.parser")

    # Remove unnecessary page elements
    for element in soup(["script", "style", "nav", "footer", "header"]):
        element.decompose()

    title = soup.title.get_text(strip=True) if soup.title else file_path.stem

    text = soup.get_text(separator=" ", strip=True)

    return {
        "title": title,
        "content": text,
        "source_file": file_path.name,
        "source_url": SOURCE_URLS.get(file_path.name, ""),
        "page": None,
        "format": "HTML"
    }


def load_pdf(file_path):
    """Extract text from each page of a PDF."""

    reader = PdfReader(str(file_path))
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():

            documents.append({
                "title": file_path.stem,
                "content": text,
                "source_file": file_path.name,
                "source_url": "",
                "page": page_number,
                "format": "PDF"
            })

    return documents


def load_documents(directory=DOCUMENT_DIR):
    """Load all supported healthcare documents."""

    directory = Path(directory)

    if not directory.exists():
        raise FileNotFoundError(
            f"Document directory not found: {directory}"
        )

    documents = []

    for file_path in directory.iterdir():

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() == ".html":

            document = load_html(file_path)

            if document["content"].strip():
                documents.append(document)

        elif file_path.suffix.lower() == ".pdf":

            documents.extend(load_pdf(file_path))

    return documents


if __name__ == "__main__":

    documents = load_documents()

    print("\n========== DOCUMENT LOADER ==========")

    print("Total documents loaded:", len(documents))

    for index, document in enumerate(documents, start=1):

        print(f"\nDocument {index}")
        print("Title:", document["title"])
        print("File:", document["source_file"])
        print("Format:", document["format"])
        print("Page:", document["page"])
        print("Content length:", len(document["content"]))
        print("Source:", document["source_url"])

        print("\nContent preview:")
        print(document["content"][:300])

    print("\nDocument loading completed!")
