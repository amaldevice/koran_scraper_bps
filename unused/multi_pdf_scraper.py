import os
import re
import json
import glob
from pathlib import Path
from datetime import datetime
import pymupdf4llm
import pdfplumber

class MultiPDFScraper:
    """Scraper untuk mengekstrak artikel dari multiple PDF koran"""

    def __init__(self, pdf_folder=".", output_folder="./output"):
        self.pdf_folder = Path(pdf_folder)
        self.output_folder = Path(output_folder)
        self.output_folder.mkdir(exist_ok=True)

        # Daftar judul artikel yang diketahui (dapat diperluas)
        self.known_titles = [
            "Musda Molor, Idah Gerah",
            "Kepala Daerah Dipilih DPRD Menguat",
            "DUALISME PPP",
            "Kebutuhan Pangan Pemkabgor Komitmen Rakyat Jadi Prioritas",
            "DUALISME PPP",
            "GORONTALO - GP -",
            "Pengadaan Psikologi Forensik Dinilai Penting",
            "Komisi III Warning Jangan Molor",
            "Masalah Lahan Karet-Tebu Terus Didalami",
            "Kualitas SDM Jadi Sorotan",
            "Dua Tersangka Bom Ikan Segera Diadili",
            "Objek Wisata Pemandian Lombongo Telan Korban",
            "DATA PeneriMA bAnSoS dibenAHi",
            "WAKIL GUBERNUR IDAH SYAHIDAH RUSLI HABIBIE TERUS PANTAU SPPG DI GORONTALO"
        ]

    def find_pdf_files(self):
        """Cari semua file PDF di folder"""
        pdf_pattern = "*.pdf"
        pdf_files = list(self.pdf_folder.glob(pdf_pattern))
        return sorted(pdf_files)

    def extract_metadata_from_filename(self, filename):
        """Ekstrak metadata dari nama file PDF"""
        # Contoh pola: "08.12.2025.GP.pdf" -> date: 2025-12-08, source: GP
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

    def convert_pdf_to_markdown(self, pdf_path):
        """Konversi PDF ke markdown menggunakan pymupdf4llm"""
        try:
            print(f"[INFO] Mengkonversi PDF ke markdown: {pdf_path}")
            markdown_content = pymupdf4llm.to_markdown(pdf_path)
            return markdown_content
        except Exception as e:
            print(f"[ERROR] Error converting PDF {pdf_path}: {e}")
            return None

    def extract_articles_from_markdown(self, markdown_content, metadata):
        """Ekstrak artikel dari konten markdown menggunakan algoritma yang telah teruji"""
        articles = []
        lines = markdown_content.split('\n')

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Cari judul artikel yang diketahui
            for title in self.known_titles:
                if title in line:
                    # Cari GP marker setelah judul
                    j = i + 1
                    content_lines = []

                    while j < len(lines) and j < i + 100:
                        next_line = lines[j].strip()

                        # Jika menemukan GP marker, mulai kumpulkan konten
                        if '**' in next_line and '-GP' in next_line.upper():
                            # Kumpulkan konten setelah GP marker
                            k = j + 1
                            while k < len(lines) and k < j + 50:
                                content_line = lines[k].strip()

                                # Stop jika menemukan judul artikel lain atau section break
                                if any(other_title in content_line for other_title in self.known_titles if other_title != title):
                                    break
                                if content_line.startswith('###') or 'BERSAMBUNG KE' in content_line.upper():
                                    break
                                if content_line.upper().startswith('OLEH:') or content_line.startswith('(') and content_line.endswith(')'):
                                    k += 1
                                    continue

                                # Tambahkan konten yang valid
                                if content_line and len(content_line) > 10 and not content_line.startswith('**'):
                                    content_lines.append(content_line)

                                k += 1

                            # Buat artikel jika ada konten
                            if content_lines:
                                full_content = self.clean_content(' '.join(content_lines))

                                if len(full_content.split()) > 20:
                                    article = {
                                        "judul": title,
                                        "konten": full_content,
                                        "halaman_mulai": 1,
                                        "metadata": metadata
                                    }
                                    articles.append(article)

                            i = k - 1
                            break

            i += 1

        return articles

    def clean_content(self, text):
        """Bersihkan konten artikel"""
        # Hapus continuation markers
        text = re.sub(r'Bersambung ke Hal\.\d+', '', text)
        text = re.sub(r'Bersambung ke\s*Hal\.\s*\d+', '', text)

        # Hapus photo captions
        text = re.sub(r'\(FOTO[^)]*\)', '', text, flags=re.IGNORECASE)

        # Hapus author bylines
        text = re.sub(r'Oleh:\s*[^,\n]+', '', text, flags=re.IGNORECASE)

        # Bersihkan whitespace berlebih
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    def process_single_pdf(self, pdf_path):
        """Proses satu file PDF"""
        print(f"[INFO] Memproses: {pdf_path}")

        # Ekstrak metadata
        metadata = self.extract_metadata_from_filename(pdf_path)

        # Konversi ke markdown
        markdown_content = self.convert_pdf_to_markdown(pdf_path)
        if not markdown_content:
            return None

        # Ekstrak artikel
        articles = self.extract_articles_from_markdown(markdown_content, metadata)

        # Simpan markdown (opsional)
        markdown_filename = f"{metadata['filename']}.md"
        markdown_path = self.output_folder / markdown_filename
        with open(markdown_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        result = {
            'metadata': metadata,
            'articles': articles,
            'total_articles': len(articles)
        }

        print(f"[SUCCESS] Selesai memproses {pdf_path}: {len(articles)} artikel")

        return result

    def process_all_pdfs(self):
        """Proses semua PDF di folder"""
        pdf_files = self.find_pdf_files()

        if not pdf_files:
            print("[ERROR] Tidak ada file PDF ditemukan di folder:", self.pdf_folder)
            return None

        print(f"[INFO] Ditemukan {len(pdf_files)} file PDF")
        print("=" * 50)

        all_results = []
        total_articles = 0

        for pdf_file in pdf_files:
            result = self.process_single_pdf(pdf_file)
            if result:
                all_results.append(result)
                total_articles += result['total_articles']

        # Simpan hasil gabungan
        consolidated_result = {
            'summary': {
                'total_pdfs': len(all_results),
                'total_articles': total_articles,
                'processed_at': datetime.now().isoformat(),
                'pdf_folder': str(self.pdf_folder)
            },
            'results': all_results
        }

        # Simpan sebagai JSON
        output_json = self.output_folder / "consolidated_results.json"
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(consolidated_result, f, ensure_ascii=False, indent=2)

        # Simpan sebagai CSV untuk kemudahan analisis
        self.save_as_csv(all_results)

        print("=" * 50)
        print("RINGKASAN PROSES")
        print(f"Total PDF diproses: {len(all_results)}")
        print(f"Total artikel diekstrak: {total_articles}")
        print(f"Hasil disimpan di: {self.output_folder}")

        return consolidated_result

    def save_as_csv(self, results):
        """Simpan hasil sebagai CSV"""
        import csv

        csv_path = self.output_folder / "articles_summary.csv"

        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['source', 'date', 'filename', 'judul', 'word_count', 'halaman_mulai']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()

            for result in results:
                metadata = result['metadata']
                for article in result['articles']:
                    writer.writerow({
                        'source': metadata['source'],
                        'date': metadata['date_str'],
                        'filename': metadata['filename'],
                        'judul': article['judul'],
                        'word_count': len(article['konten'].split()),
                        'halaman_mulai': article['halaman_mulai']
                    })

        print(f"CSV summary disimpan: {csv_path}")

def main():
    """Main function"""
    print("MULTI-PDF KORAN SCRAPER")
    print("=" * 50)

    # Inisialisasi scraper
    scraper = MultiPDFScraper(pdf_folder=".", output_folder="./output")

    # Proses semua PDF
    results = scraper.process_all_pdfs()

    if results:
        print("Proses selesai!")
        print("\nFile output:")
        print("- consolidated_results.json (hasil lengkap)")
        print("- articles_summary.csv (ringkasan CSV)")
        print("- *.md (file markdown per PDF)")
    else:
        print("Tidak ada PDF yang berhasil diproses")

if __name__ == "__main__":
    main()
