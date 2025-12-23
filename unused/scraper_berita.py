import re
import json
from pathlib import Path

def extract_news_from_markdown(markdown_file):
    """
    Extract judul berita dan content dari file markdown koran

    Args:
        markdown_file (str): Path ke file markdown

    Returns:
        list: List of dictionaries dengan judul dan content berita
    """
    try:
        with open(markdown_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Split content berdasarkan baris
        lines = content.split('\n')

        news_articles = []
        current_article = None

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Cari judul berita (format **judul**)
            title_match = re.search(r'\*\*(.*?)\*\*', line)
            if title_match:
                title = title_match.group(1).strip()

                # Filter judul yang valid (panjang > 10 karakter dan bukan header koran)
                skip_patterns = [
                    'GORONTALO POST', 'Terverifikasi Faktual', 'Dewan Pers',
                    'www.gorontalopost.id', 'Pertama dan Terbesar di Gorontalo',
                    'HARIAN', 'Rp. 10.000,-', 'Senin,', 'TAHUN',
                    'GORONTALO -GP', 'GORONTALO - GP', 'Oleh:', 'bersama',
                    'Dikaji PDIP', 'DIPICU MASALAH PRIBADI'
                ]

                # Skip jika judul terlalu pendek atau mengandung pola yang tidak diinginkan
                skip_title = False
                if len(title) < 10:
                    skip_title = True
                else:
                    for pattern in skip_patterns:
                        if pattern.lower() in title.lower():
                            skip_title = True
                            break

                if not skip_title:
                    # Jika ada artikel sebelumnya yang belum disimpan, simpan dulu
                    if current_article and current_article['content'].strip():
                        # Pastikan content cukup panjang (minimal 100 karakter)
                        if len(current_article['content']) > 100:
                            news_articles.append(current_article)

                    # Mulai artikel baru
                    current_article = {
                        'judul': title,
                        'content': ''
                    }

            # Jika ada artikel yang sedang diproses, tambahkan content
            elif current_article and line:
                # Skip baris kosong dan baris yang mengandung pola tertentu
                if (line.strip() and
                    not line.startswith('####') and
                    not 'Bersambung ke' in line and
                    not line.startswith('**') and  # Skip bold text yang bukan judul
                    not 'terbit Senin' in line.lower() and
                    not 'halaman' in line.lower()):

                    current_article['content'] += line + ' '

            i += 1

        # Simpan artikel terakhir jika ada
        if current_article and current_article['content'].strip() and len(current_article['content']) > 100:
            news_articles.append(current_article)

        # Bersihkan content dari spasi berlebihan dan pola yang tidak diinginkan
        for article in news_articles:
            # Bersihkan content
            content = re.sub(r'\s+', ' ', article['content']).strip()

            # Remove content yang mengandung pola tertentu
            content = re.sub(r'_dari halaman \d+_\s*', '', content)
            content = re.sub(r'\(\*\*\w+\*\*\)\s*', '', content)
            content = re.sub(r'\(\w+\)\s*$', '', content)  # Remove author signatures at end

            article['content'] = content

        return news_articles

    except Exception as e:
        print(f"Error processing markdown: {e}")
        return []

def save_to_json(news_articles, output_file):
    """Save news articles to JSON file"""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(news_articles, f, ensure_ascii=False, indent=2)
        print(f"Berhasil menyimpan {len(news_articles)} artikel ke {output_file}")
    except Exception as e:
        print(f"Error saving to JSON: {e}")

def save_to_csv(news_articles, output_file):
    """Save news articles to CSV file"""
    try:
        import csv
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['judul', 'content'])
            writer.writeheader()
            writer.writerows(news_articles)
        print(f"Berhasil menyimpan {len(news_articles)} artikel ke {output_file}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

def main():
    # File input dan output
    markdown_file = "koran_gp.md"
    json_output = "berita_gp.json"
    csv_output = "berita_gp.csv"

    # Extract berita dari markdown
    news_articles = extract_news_from_markdown(markdown_file)

    if news_articles:
        print(f"Berhasil mengekstrak {len(news_articles)} artikel berita")
        print("\nDaftar Judul Berita:")
        print("-" * 50)

        for i, article in enumerate(news_articles[:10], 1):  # Tampilkan 10 pertama
            print(f"{i}. {article['judul']}")
            print(f"   Content preview: {article['content'][:100]}...")
            print()

        # Save ke JSON dan CSV
        save_to_json(news_articles, json_output)
        save_to_csv(news_articles, csv_output)

        print(f"\nFile tersimpan:")
        print(f"- JSON: {json_output}")
        print(f"- CSV: {csv_output}")

    else:
        print("Tidak ada artikel berita yang berhasil diekstrak")

if __name__ == "__main__":
    main()
