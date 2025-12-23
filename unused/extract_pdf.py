import pymupdf4llm
import os
from pathlib import Path

def extract_pdf_to_markdown(pdf_path, output_path=None):
    """
    Extract PDF content to Markdown format

    Args:
        pdf_path (str): Path to the PDF file
        output_path (str, optional): Path to save the markdown file. If None, saves as pdf_path.md

    Returns:
        str: Markdown content
    """
    try:
        # Check if PDF file exists
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        print(f"Extracting PDF: {pdf_path}")

        # Extract to markdown
        md_text = pymupdf4llm.to_markdown(pdf_path)

        # Determine output path
        if output_path is None:
            pdf_name = Path(pdf_path).stem
            output_path = f"{pdf_name}.md"

        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_text)

        print(f"Markdown saved to: {output_path}")
        return md_text

    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return None

def main():
    # PDF file in current directory
    pdf_file = "08.12.2025.GP.pdf"
    output_file = "koran_gp.md"

    # Extract PDF to markdown
    markdown_content = extract_pdf_to_markdown(pdf_file, output_file)

    if markdown_content:
        print(f"\nExtraction completed! Markdown file: {output_file}")
        print(f"First 500 characters of content:")
        print("-" * 50)
        print(markdown_content[:500])
        print("-" * 50)
    else:
        print("Failed to extract PDF")

if __name__ == "__main__":
    main()
