from pypdf import PdfReader


def read_file(file_path):
    try:
        # TXT files
        if file_path.endswith(".txt"):
            with open(file_path, "r", encoding="utf-8") as file:
                return file.read()

        # PDF files
        elif file_path.endswith(".pdf"):
            reader = PdfReader(file_path)
            text = ""

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:  # avoid None
                    text += page_text + "\n"

            if not text.strip():
                print("PDF is empty or unreadable")
                return None

            return text

        # Unsupported type
        else:
            print("Unsupported file type. Use .txt or .pdf")
            return None

    except FileNotFoundError:
        print("File not found. Check the path.")
        return None

    except Exception as e:
        print(f"Error reading file: {e}")
        return None