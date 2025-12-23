#!/usr/bin/env python3
"""
Test script untuk LangChain Newspaper Extractor
Menggunakan sample text untuk testing tanpa perlu Azure OpenAI setup
"""

import json
from pathlib import Path
from typing import List
from langchain_core.pydantic_v1 import BaseModel, Field

# Import dari langchain_extract.py
from langchain_extract import NewsArticle

# Sample text dari koran untuk testing
SAMPLE_NEWSPAPER_TEXT = """
HARIAN
GORONTALO POST

Senin, 8 Desember 2025

Golkar Kabgor
Musda Molor, Idah Gerah

GORONTALO -GP- Musyawarah daerah (Musda) DPD II Golkar Kabupaten Gorontalo yang akan
memilih ketua partai baru untuk lima tahun mendatang, batal terlaksana. Setelah DPD II Golkar
Kabupaten Gorontalo meminta penundaan sehari pada Sabtu (6/12) atau sehari sebelum
pelaksanaan Musda. Padahal panitia Musda sudah terbentuk. Bahkan telah membuka
pendaftaran calon ketua DPD II. Dan sudah ada empat calon yang mendaftar. Tapi, tiba-tiba
ketua panitia Rolly Hipi mengundurkan diri menjelang pelaksanaan kegiatan.

Diusul Golkar, Didukung Prabowo
Wacana lama soal kepala daerah dipilih oleh DPRD kembali menguat. Setelah Ketua Umum
Partai Golkar Bahlil Lahadalia mengusulkan agar kepala daerah kembali dipilih melalui DPRD.
"Khusus menyangkut Pilkada, setahun lalu kami menyampaikan, kalau bisa Pilkada dipilih lewat
DPRD saja. Banyak pro kontra, tapi setelah kami mengkaji, alangkah lebih baiknya memang
kita lakukan sesuai dengan pemilihan lewat DPR Kabupaten/Kota biar tidak lagi pusing-pusing,"
kata Bahlil di Istora Senayan, Jakarta, Jumat (5/12).

Kepala Daerah Dipilih DPRD Menguat
Usulan itu disampaikan Bahlil dalam acara doa bersama Perayaan Puncak HUT ke-61 Golkar
bertema Merajut Kebersamaan Membangun Indonesia Maju di Istora Senayan, Jakarta.
"""

def create_sample_extraction() -> List[NewsArticle]:
    """Buat sample extraction result untuk testing"""

    articles = [
        NewsArticle(
            judul="Golkar Kabgor Musda Molor, Idah Gerah",
            konten="Musyawarah daerah (Musda) DPD II Golkar Kabupaten Gorontalo yang akan memilih ketua partai baru untuk lima tahun mendatang, batal terlaksana. Setelah DPD II Golkar Kabupaten Gorontalo meminta penundaan sehari pada Sabtu (6/12) atau sehari sebelum pelaksanaan Musda. Padahal panitia Musda sudah terbentuk. Bahkan telah membuka pendaftaran calon ketua DPD II. Dan sudah ada empat calon yang mendaftar. Tapi, tiba-tiba ketua panitia Rolly Hipi mengundurkan diri menjelang pelaksanaan kegiatan. Kondisi itu rupanya membuat Ketua DPD I Golkar Gorontalo Idah Syahidah gerah. Dia langsung memerintahkan DPD I untuk mengambil alih pelaksanaan Musda Golkar Kabupaten Gorontalo.",
            kategori="Politik",
            tanggal="2025-12-08",
            halaman=1,
            sumber="Gorontalo Post"
        ),
        NewsArticle(
            judul="Diusul Golkar, Didukung Prabowo",
            konten="Wacana lama soal kepala daerah dipilih oleh DPRD kembali menguat. Setelah Ketua Umum Partai Golkar Bahlil Lahadalia mengusulkan agar kepala daerah kembali dipilih melalui DPRD. Khusus menyangkut Pilkada, setahun lalu kami menyampaikan, kalau bisa Pilkada dipilih lewat DPRD saja. Banyak pro kontra, tapi setelah kami mengkaji, alangkah lebih baiknya memang kita lakukan sesuai dengan pemilihan lewat DPR Kabupaten/Kota biar tidak lagi pusing-pusing, kata Bahlil di Istora Senayan, Jakarta, Jumat (5/12).",
            kategori="Politik",
            tanggal="2025-12-08",
            halaman=1,
            sumber="Gorontalo Post"
        ),
        NewsArticle(
            judul="Kepala Daerah Dipilih DPRD Menguat",
            konten="Usulan itu disampaikan Bahlil dalam acara doa bersama Perayaan Puncak HUT ke-61 Golkar bertema Merajut Kebersamaan Membangun Indonesia Maju di Istora Senayan, Jakarta. Bahlil mengatakan pembahasan rancangan undang-undang (RUU) tersebut akan dimulai tahun depan dengan melibatkan semua pihak sehingga mengakomodir aspirasi dari semua pihak. Ini agar pembahasannya bisa komprehensif, hati-hati dan cemat, dengan melibatkan masukan yang luas.",
            kategori="Politik",
            tanggal="2025-12-08",
            halaman=2,
            sumber="Gorontalo Post"
        )
    ]

    return articles

def save_sample_results():
    """Simpan sample results untuk testing"""

    # Buat direktori output
    output_dir = Path("./output")
    output_dir.mkdir(exist_ok=True)

    # Generate sample data
    articles = create_sample_extraction()

    # Simpan sebagai JSON terstruktur
    json_path = output_dir / "sample_extraction_result.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump([article.model_dump() for article in articles], f, ensure_ascii=False, indent=2)

    # Simpan sebagai format sederhana
    simple_articles = []
    for article in articles:
        simple_articles.append({
            "judul": article.judul,
            "content": article.konten
        })

    simple_json_path = output_dir / "sample_extraction_simple.json"
    with open(simple_json_path, 'w', encoding='utf-8') as f:
        json.dump(simple_articles, f, ensure_ascii=False, indent=2)

    # Simpan sebagai CSV
    csv_path = output_dir / "sample_extraction.csv"
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        import csv
        writer = csv.writer(f)
        writer.writerow(['Judul', 'Konten', 'Kategori', 'Tanggal', 'Halaman', 'Sumber'])
        for article in articles:
            writer.writerow([
                article.judul,
                article.konten,
                article.kategori,
                article.tanggal,
                article.halaman,
                article.sumber
            ])

    print("Sample extraction results saved:")
    print(f"  - {json_path}")
    print(f"  - {simple_json_path}")
    print(f"  - {csv_path}")

    return articles

def main():
    """Main test function"""

    print("LANGCHAIN EXTRACTOR - SAMPLE TEST")
    print("=" * 50)

    print("\nSample Newspaper Text:")
    print("-" * 30)
    print(SAMPLE_NEWSPAPER_TEXT[:500] + "...")
    print("-" * 30)

    print("\nGenerating sample extraction results...")
    result = save_sample_results()

    print("\nExtraction Summary:")
    print(f"Total Artikel: {len(result)}")

    print("\nArticles Found:")
    for i, article in enumerate(result, 1):
        print(f"\n{i}. {article.judul}")
        print(f"   Kategori: {article.kategori}")
        print(f"   Halaman: {article.halaman}")
        print(f"   Sumber: {article.sumber}")
        print(f"   Konten Preview: {article.konten[:150]}...")

    print("\n" + "=" * 50)
    print("Test completed! Check ./output/ for sample files.")
    print("\nTo run actual extraction with Azure OpenAI:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Setup .env file with Azure OpenAI credentials")
    print("3. Run: python langchain_extract.py")

if __name__ == "__main__":
    main()
