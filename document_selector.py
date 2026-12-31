
from tkinter import Tk, filedialog


def select_documents():

    root = Tk()
    root.withdraw()

    root.attributes("-topmost", True)

    file_paths = filedialog.askopenfilenames(
        title="Select Documents",
        filetypes=[
            ("Supported Documents", "*.pdf *.docx *.pptx"),
            ("PDF Files", "*.pdf"),
            ("Word Documents", "*.docx"),
            ("PowerPoint Presentations", "*.pptx")
        ]
    )

    root.destroy()

    return file_paths


if __name__ == "__main__":

    documents = select_documents()

    if documents:

        print("\nSelected Documents:")

        for document in documents:
            print(document)

    else:

        print("\nNo documents selected.")
