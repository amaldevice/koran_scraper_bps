import os
import json
import re
from datetime import datetime
from typing import List, Optional
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# LangChain imports
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
import traceback

# Azure OpenAI imports
from langchain_openai import AzureChatOpenAI

# Pydantic models for structured output
class NewsArticle(BaseModel):
    """Model untuk artikel berita yang terstruktur"""
    judul: str = Field(description="Judul lengkap dari artikel berita")
    konten: str = Field(description="Isi lengkap konten artikel berita")
    kategori: str = Field(description="Kategori berita: Politik, Ekonomi, Olahraga, Sosial, Kesehatan, Pendidikan, dll")
    tanggal: str = Field(description="Tanggal publikasi berita dalam format YYYY-MM-DD")
    halaman: int = Field(description="Nomor halaman di mana artikel ditemukan")
    sumber: str = Field(description="Sumber koran")

class NewsArticlesList(BaseModel):
    """Wrapper untuk list of NewsArticle"""
    articles: List[NewsArticle] = Field(description="Daftar artikel berita")

class NewspaperExtractor:
    """Kelas untuk mengekstrak artikel berita dari PDF koran menggunakan LangChain dan Azure OpenAI"""

    def __init__(self, azure_endpoint: str = None, azure_key: str = None, api_version: str = "2024-02-01"):
        """
        Inisialisasi extractor dengan Azure OpenAI

        Args:
            azure_endpoint: Azure OpenAI endpoint URL
            azure_key: Azure OpenAI API key
            api_version: API version untuk Azure OpenAI
        """
        self.azure_endpoint = azure_endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")
        self.azure_key = azure_key or os.getenv("AZURE_OPENAI_API_KEY")
        self.api_version = api_version

        if not self.azure_endpoint or not self.azure_key:
            raise ValueError("Azure OpenAI endpoint dan API key harus disediakan atau di-set sebagai environment variables")

        # Inisialisasi Azure OpenAI model
        self.llm = AzureChatOpenAI(
            azure_endpoint=self.azure_endpoint,
            api_key=self.azure_key,
            api_version=self.api_version,
            deployment_name="grok-4-fast-non-reasoning",  # Ganti dengan deployment name Anda
            temperature=0.1,
            max_tokens=None
        )

        # Setup parser untuk output terstruktur
        self.parser = PydanticOutputParser(pydantic_object=NewsArticlesList)

        # Setup text splitter untuk memecah dokumen panjang
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=4000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )

    def extract_metadata_from_filename(self, filename: str) -> dict:
        """Ekstrak metadata dari nama file PDF"""
        basename = Path(filename).stem

        metadata = {
            'filename': basename,
            'full_path': str(filename),
            'source': 'unknown',
            'date': None,
            'date_str': None
        }

        # Pattern untuk tanggal: DD.MM.YYYY atau DD-MM-YYYY
        date_pattern = r'(\d{1,2})[.\-](\d{1,2})[.\-](\d{4})'
        match = re.search(date_pattern, basename)

        if match:
            day, month, year = match.groups()
            try:
                date_obj = datetime(int(year), int(month), int(day))
                metadata['date'] = date_obj.isoformat()
                metadata['date_str'] = date_obj.strftime('%d %B %Y')
            except ValueError:
                pass

        # Deteksi sumber (GP = Gorontalo Post, dll)
        if 'GP' in basename.upper():
            metadata['source'] = 'Gorontalo Post'
        elif 'POS' in basename.upper():
            metadata['source'] = 'Pos Indonesia'
        elif 'KOMPAS' in basename.upper():
            metadata['source'] = 'Kompas'

        return metadata

    def load_and_split_pdf(self, pdf_path: str) -> tuple:
        """
        Load PDF dan split menjadi chunks untuk processing

        Returns:
            tuple: (chunks, metadata)
        """
        print(f"[INFO] Loading PDF: {pdf_path}")

        # Load PDF menggunakan PyMuPDFLoader
        loader = PyMuPDFLoader(pdf_path)
        documents = loader.load()

        # Ekstrak metadata dari filename
        metadata = self.extract_metadata_from_filename(pdf_path)

        # Split documents menjadi chunks
        chunks = self.text_splitter.split_documents(documents)

        print(f"[INFO] PDF loaded: {len(documents)} pages, split into {len(chunks)} chunks")

        return chunks, metadata

    def create_extraction_prompt(self) -> ChatPromptTemplate:
        """Buat prompt template untuk ekstraksi artikel"""

        template = """
        Anda adalah AI yang ahli dalam mengekstrak artikel berita dari koran Indonesia.

        EKSTRAK SEMUA ARTIKEL BERITA dari teks berikut:

        {text}

        INSTRUKSI:
        1. Cari semua judul artikel yang jelas dan kontennya
        2. Untuk setiap artikel, ekstrak:
           - judul: Judul lengkap artikel
           - konten: Isi artikel lengkap (minimal 50 kata)
           - kategori: Salah satu dari [Politik, Ekonomi, Olahraga, Sosial, Kesehatan, Pendidikan, Hukum, Lingkungan, Teknologi, Budaya, Lainnya]
           - tanggal: {default_date}
           - halaman: {page_num}
           - sumber: "Gorontalo Post"

        3. Jika artikel terpotong, gabungkan dengan artikel sebelumnya
        4. Hanya ekstrak artikel yang memiliki judul dan konten substansial
        5. Return dalam format JSON dengan key "articles" yang berisi array of articles

        {format_instructions}
        """

        prompt = ChatPromptTemplate.from_template(template)
        return prompt

    def extract_articles_from_chunk(self, chunk_text: str, page_num: int, default_date: str) -> List[NewsArticle]:
        """Ekstrak artikel dari satu chunk teks"""

        # Setup prompt dan parser
        prompt = self.create_extraction_prompt()
        chain = prompt | self.llm | self.parser

        try:
            # Jalankan ekstraksi
            result = chain.invoke({
                "text": chunk_text,
                "page_num": page_num + 1,  # Page numbering starts from 1
                "default_date": default_date,
                "format_instructions": self.parser.get_format_instructions()
            })

            # Result berupa NewsArticlesList, ambil .articles
            if isinstance(result, NewsArticlesList):
                return result.articles
            elif isinstance(result, list):
                return result
            else:
                return []

        except Exception as e:
            print(f"[WARNING] Error extracting from chunk: {e}")
            return []

    def process_pdf(self, pdf_path: str) -> List[NewsArticle]:
        """Proses PDF lengkap dan ekstrak semua artikel"""

        print(f"[INFO] Starting extraction from: {pdf_path}")

        # Load dan split PDF
        chunks, metadata = self.load_and_split_pdf(pdf_path)

        all_articles = []
        chunk_count = 0

        # Process setiap chunk
        for i, chunk in enumerate(chunks):
            chunk_count += 1
            page_num = getattr(chunk, 'metadata', {}).get('page', i)

            print(f"[INFO] Processing chunk {chunk_count}/{len(chunks)} (page {page_num + 1})")

            # Ekstrak artikel dari chunk ini
            articles = self.extract_articles_from_chunk(
                chunk.page_content,
                page_num,
                metadata['date'] or datetime.now().strftime('%Y-%m-%d')
            )

            # Set sumber untuk semua artikel
            for article in articles:
                article.sumber = metadata['source']

            all_articles.extend(articles)
            print(f"[INFO] Found {len(articles)} articles in this chunk")

        print(f"[SUCCESS] Extraction completed: {len(all_articles)} articles found")
        return all_articles

    def save_results(self, articles: List[NewsArticle], output_dir: str = "./output"):
        """Simpan hasil ekstraksi ke berbagai format"""

        # Buat direktori output jika belum ada
        Path(output_dir).mkdir(exist_ok=True)

        # Get metadata from first article
        if not articles:
            print("[WARNING] No articles to save")
            return {}

        first_article = articles[0]
        sumber = first_article.sumber
        tanggal = first_article.tanggal

        # Create safe filename by removing colons and using only date part
        date_part = tanggal.split('T')[0].replace('-', '') if 'T' in tanggal else tanggal.replace('-', '')
        base_filename = f"berita_{sumber.lower().replace(' ', '_')}_{date_part}"

        # Simpan sebagai JSON terstruktur (list of articles)
        json_path = Path(output_dir) / f"{base_filename}.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump([article.model_dump() for article in articles], f, ensure_ascii=False, indent=2)

        # Simpan sebagai format sederhana (kompatibel dengan kode existing)
        simple_articles = []
        for article in articles:
            simple_articles.append({
                "judul": article.judul,
                "content": article.konten
            })

        simple_json_path = Path(output_dir) / f"{base_filename}_simple.json"
        with open(simple_json_path, 'w', encoding='utf-8') as f:
            json.dump(simple_articles, f, ensure_ascii=False, indent=2)

        # Simpan sebagai CSV
        csv_path = Path(output_dir) / f"{base_filename}.csv"
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            import csv
            writer = csv.writer(f)

            # Header
            writer.writerow(['Judul', 'Konten', 'Kategori', 'Tanggal', 'Halaman', 'Sumber'])

            # Data
            for article in articles:
                writer.writerow([
                    article.judul,
                    article.konten,
                    article.kategori,
                    article.tanggal,
                    article.halaman,
                    article.sumber
                ])

        print(f"[INFO] Results saved to:")
        print(f"  - {json_path}")
        print(f"  - {simple_json_path}")
        print(f"  - {csv_path}")

        return {
            'structured_json': str(json_path),
            'simple_json': str(simple_json_path),
            'csv': str(csv_path)
        }

def main():
    """Main function untuk menjalankan ekstraksi"""

    print("LANGCHAIN AZURE OPENAI NEWSPAPER EXTRACTOR")
    print("=" * 60)

    # Inisialisasi extractor
    try:
        extractor = NewspaperExtractor()
    except ValueError as e:
        print(f"[ERROR] Configuration error: {e}")
        print("\nPastikan environment variables sudah di-set:")
        print("- AZURE_OPENAI_ENDPOINT")
        print("- AZURE_OPENAI_API_KEY")
        return

    # File PDF target
    pdf_file = "08.12.2025.GP.pdf"

    # Check if PDF exists
    if not os.path.exists(pdf_file):
        print(f"[ERROR] PDF file not found: {pdf_file}")
        return

    # Proses ekstraksi
    try:
        articles = extractor.process_pdf(pdf_file)

        # Tampilkan summary
        print("\n" + "=" * 60)
        print("EKSTRAKSI SELESAI")
        print(f"Total Artikel: {len(articles)}")
        print("=" * 60)

        # Tampilkan preview artikel
        if articles:
            print("\nPREVIEW ARTIKEL:")
            for i, article in enumerate(articles[:3], 1):
                print(f"\n{i}. {article.judul}")
                print(f"   Kategori: {article.kategori}")
                print(f"   Halaman: {article.halaman}")
                print(f"   Konten: {article.konten[:200]}...")

            if len(articles) > 3:
                print(f"\n... dan {len(articles) - 3} artikel lainnya")
        else:
            print("Tidak ada artikel yang ditemukan")

        # Simpan hasil
        saved_files = extractor.save_results(articles)

        print(f"\nFile output tersimpan di: {saved_files}")

    except Exception as e:
        print(f"[ERROR] Extraction failed: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
