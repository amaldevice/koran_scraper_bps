import re
import json

def extract_articles_from_markdown(markdown_file):
    """Extract articles using manual pattern matching based on observed newspaper structure"""
    articles = []

    # Known article titles from manual inspection
    known_titles = [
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

    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')

    for title in known_titles:
        # Find the title in the content
        title_index = -1
        for i, line in enumerate(lines):
            if title in line.strip():
                title_index = i
                break

        if title_index != -1:
            # Collect content after the title until next title or section break
            content_lines = []
            j = title_index + 1

            while j < len(lines):
                line = lines[j].strip()

                # Stop if we hit another known title
                if any(other_title in line for other_title in known_titles if other_title != title):
                    break

                # Stop at section breaks
                if (line.startswith('###') or
                    line.startswith('HARIAN') or
                    'BERSAMBUNG KE' in line.upper() or
                    line.upper().startswith('OLEH:')):
                    break

                # Add content if meaningful
                if line and len(line) > 5 and not line.startswith('**'):
                    content_lines.append(line)

                j += 1

            if content_lines:
                full_content = ' '.join(content_lines)
                full_content = clean_content(full_content)

                if len(full_content.split()) > 20:
                    articles.append({
                        "judul": title,
                        "konten": full_content,
                        "halaman_mulai": 1
                    })

    # If we didn't find many articles with known titles, try pattern-based extraction
    if len(articles) < 3:
        articles = extract_with_pattern_recognition(markdown_file)

    return articles

def extract_with_pattern_recognition(markdown_file):
    """Fallback method using pattern recognition"""
    articles = []

    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Simple pattern: find lines that look like article titles followed by GP markers
    lines = content.split('\n')

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Look for potential titles (lines with commas that could be article titles)
        if (len(line) > 10 and len(line) < 80 and
            ',' in line and
            not line.startswith('**') and
            not any(skip in line.upper() for skip in ['HARIAN', 'SENIN', 'WWW.', 'RP.'])):

            # Check if GP marker follows within next few lines
            gp_found = False
            for j in range(i+1, min(i+5, len(lines))):
                if '**' in lines[j] and '-GP' in lines[j].upper():
                    gp_found = True
                    break

            if gp_found:
                title = line
                content_parts = []

                # Collect content from GP marker onward
                k = i + 1
                while k < len(lines) and k < i + 50:
                    curr_line = lines[k].strip()

                    if '**' in curr_line and '-GP' in curr_line.upper():
                        # Start collecting from here
                        m = k + 1
                        while m < len(lines) and m < k + 30:
                            content_line = lines[m].strip()
                            if (content_line and
                                not content_line.startswith('###') and
                                not 'BERSAMBUNG KE' in content_line.upper()):
                                content_parts.append(content_line)
                            m += 1
                        break
                    k += 1

                if content_parts:
                    full_content = ' '.join(content_parts)
                    full_content = clean_content(full_content)

                    if len(full_content.split()) > 30:
                        articles.append({
                            "judul": title,
                            "konten": full_content,
                            "halaman_mulai": 1
                        })

                        i = k  # Skip processed lines

        i += 1

    return articles

def clean_content(text):
    """Clean article content"""
    # Remove continuation markers
    text = re.sub(r'Bersambung ke Hal\.\d+', '', text)
    text = re.sub(r'Bersambung ke\s*Hal\.\s*\d+', '', text)

    # Remove photo captions
    text = re.sub(r'\(FOTO[^)]*\)', '', text, flags=re.IGNORECASE)

    # Remove author bylines
    text = re.sub(r'Oleh:\s*[^,\n]+', '', text, flags=re.IGNORECASE)

    # Clean up extra whitespace
    text = re.sub(r'\s+', ' ', text)

    return text.strip()

# Extract from markdown file
markdown_file = "koran_gp.md"
articles = extract_articles_from_markdown(markdown_file)

print(f"Extracted {len(articles)} articles from markdown")

# Save results
with open("gorontalo_post_2025_12_08.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

print(f"Results saved to gorontalo_post_2025_12_08.json")

# Script is now focused on extracting from markdown file

with open("gorontalo_post_2025_12_08.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

