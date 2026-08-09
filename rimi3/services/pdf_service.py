import pypdf

def count_pdf_pages(file_path):
    try:
        reader = pypdf.PdfReader(file_path)
        return len(reader.pages)
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
        return 0