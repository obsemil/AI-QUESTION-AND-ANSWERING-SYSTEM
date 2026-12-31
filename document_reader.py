
from pathlib import Path
from pypdf import PdfReader
from docx import Document
from pptx import Presentation


def read_document(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("The selected file does not exist.")

    file_extension = file_path.suffix.lower()

    document_text = ""

    if file_extension == ".pdf":

        reader = PdfReader(file_path)

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text()

            document_text += f"\n\nPAGE {page_number}\n"

            if text:
                document_text += text + "\n"

    elif file_extension == ".docx":

        document = Document(file_path)

        for paragraph in document.paragraphs:

            if paragraph.text.strip():

                if paragraph.style.name.startswith("Heading"):
                    document_text += (
                        f"\n\nSECTION: {paragraph.text}\n"
                    )
                else:
                    document_text += paragraph.text + "\n"

        for table_number, table in enumerate(
            document.tables, start=1
        ):

            document_text += (
                f"\nTABLE {table_number}\n"
            )

            for row in table.rows:

                document_text += " | ".join(
                    cell.text for cell in row.cells
                ) + "\n"

    elif file_extension == ".pptx":

        presentation = Presentation(file_path)

        for slide_number, slide in enumerate(
            presentation.slides, start=1
        ):

            document_text += (
                f"\n\nSLIDE {slide_number}\n"
            )

            for shape in slide.shapes:

                if shape.has_text_frame:
                    document_text += shape.text + "\n"

                if shape.has_table:

                    for row in shape.table.rows:

                        document_text += " | ".join(
                            cell.text for cell in row.cells
                        ) + "\n"

    else:

        raise ValueError(
            "Only PDF, Word (.docx), and PowerPoint (.pptx) files are supported."
        )

    if not document_text.strip():
        raise ValueError(
            "No readable text was found in this document."
        )

    return document_text


if __name__ == "__main__":

    file_path = input(
        "Enter the full path of your document: "
    )

    try:

        text = read_document(file_path)

        print("\nDocument read successfully!")
        print("--------------------------------")
        print(text)

    except Exception as error:

        print("\nError reading document:", error)
