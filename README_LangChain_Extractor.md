# LangChain Azure OpenAI Newspaper Extractor

Sistem ekstraksi artikel berita dari koran PDF menggunakan LangChain, Azure OpenAI, dan Pydantic untuk output terstruktur.

## Fitur

- ✅ Ekstraksi judul artikel berita
- ✅ Ekstraksi isi konten lengkap
- ✅ Klasifikasi kategori otomatis (Politik, Ekonomi, Olahraga, dll.)
- ✅ Deteksi tanggal publikasi
- ✅ Identifikasi nomor halaman
- ✅ Output terstruktur menggunakan Pydantic models
- ✅ Multiple format output (JSON, CSV)

## Persyaratan

### Dependencies Python
```bash
pip install -r requirements.txt
```

### Azure OpenAI Setup
1. Buat Azure OpenAI resource di Azure Portal
2. Deploy model GPT-4
3. Dapatkan endpoint URL dan API key
4. Set environment variables atau buat file `.env`

## Konfigurasi

### 1. Environment Variables
Copy `env.example` ke `.env` dan isi dengan data Azure OpenAI Anda:

```bash
cp env.example .env
```

Edit file `.env`:
```env
AZURE_OPENAI_ENDPOINT=https://your-resource-name.openai.azure.com/
AZURE_OPENAI_API_KEY=your-actual-api-key
AZURE_OPENAI_API_VERSION=2024-02-01
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
```

### 2. Atau Set Environment Variables Langsung
```bash
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
export AZURE_OPENAI_API_KEY="your-api-key"
```

## Penggunaan

### Ekstraksi Dasar
```bash
python langchain_extract.py
```

Script akan:
1. Load PDF `08.12.2025.GP.pdf`
2. Ekstrak semua artikel menggunakan Azure OpenAI
3. Simpan hasil ke folder `./output/`

## Output

Sistem menghasilkan 3 file output:

### 1. `berita_gorontalo_post_20251208.json` (Structured)
```json
{
  "sumber": "Gorontalo Post",
  "tanggal_terbit": "2025-12-08",
  "total_artikel": 15,
  "artikel": [
    {
      "judul": "Judul Artikel",
      "konten": "Isi lengkap artikel...",
      "kategori": "Politik",
      "tanggal": "2025-12-08",
      "halaman": 1
    }
  ]
}
```

### 2. `berita_gorontalo_post_20251208_simple.json` (Simple)
```json
[
  {
    "judul": "Judul Artikel",
    "content": "Isi artikel..."
  }
]
```

### 3. `berita_gorontalo_post_20251208.csv`
```csv
Judul,Konten,Kategori,Tanggal,Halaman
"Judul Artikel","Isi lengkap...","Politik","2025-12-08",1
```

## Arsitektur Sistem

### Komponen Utama

1. **NewspaperExtractor Class**
   - Mengelola koneksi Azure OpenAI
   - Mengatur prompt dan parsing
   - Mengkoordinasi proses ekstraksi

2. **Pydantic Models**
   - `NewsArticle`: Model untuk artikel individual
   - `NewspaperExtraction`: Model untuk hasil ekstraksi lengkap

3. **LangChain Components**
   - `PyMuPDFLoader`: Load PDF ke documents
   - `RecursiveCharacterTextSplitter`: Split teks panjang
   - `AzureChatOpenAI`: LLM untuk ekstraksi
   - `ChatPromptTemplate`: Template prompt terstruktur

### Flow Proses

1. **Load PDF** → Split ke chunks
2. **Extract Metadata** → Dari filename (tanggal, sumber)
3. **Process Chunks** → Ekstrak artikel per chunk
4. **Structure Output** → Validasi dengan Pydantic
5. **Save Results** → Multiple formats

## Kategorisasi Artikel

Sistem mengklasifikasikan artikel ke kategori:
- **Politik**: Berita tentang pemerintah, partai, pemilu
- **Ekonomi**: Bisnis, keuangan, perdagangan
- **Olahraga**: Olahraga, event olahraga
- **Sosial**: Masyarakat, budaya, kesejahteraan
- **Kesehatan**: Medis, rumah sakit, pandemi
- **Pendidikan**: Sekolah, universitas, pelatihan
- **Hukum**: Kepolisian, pengadilan, regulasi
- **Lingkungan**: Alam, konservasi, bencana
- **Teknologi**: IT, inovasi, digital
- **Budaya**: Seni, tradisi, hiburan
- **Lainnya**: Kategori tidak teridentifikasi

## Troubleshooting

### Error: Azure OpenAI Configuration
```
Configuration error: Azure OpenAI endpoint dan API key harus disediakan
```
**Solusi**: Pastikan environment variables sudah di-set dengan benar.

### Error: PDF File Not Found
```
PDF file not found: 08.12.2025.GP.pdf
```
**Solusi**: Pastikan file PDF berada di direktori yang sama dengan script.

### Error: Token Limit Exceeded
**Solusi**: Sistem otomatis split PDF ke chunks, tapi untuk PDF sangat besar, kurangi `chunk_size` di `RecursiveCharacterTextSplitter`.

## Perbandingan dengan Sistem Lama

| Aspek | Sistem Lama | LangChain Extractor |
|-------|-------------|-------------------|
| Struktur Output | Judul + Konten saja | Lengkap: Judul, Konten, Kategori, Tanggal, Halaman |
| AI Model | Tidak ada | Azure OpenAI GPT-4 |
| Kategorisasi | Manual | Otomatis |
| Validasi | Tidak ada | Pydantic validation |
| Format Output | JSON simple | JSON structured + CSV |
| Akurasi | Manual pattern matching | AI-powered understanding |

## Pengembangan Lanjutan

### Menambah Kategori Baru
Edit list kategori di prompt template dalam method `create_extraction_prompt()`.

### Menambah Field Output
1. Update `NewsArticle` model di Pydantic
2. Update prompt template
3. Update parser chain

### Integrasi dengan Database
Gunakan hasil ekstraksi untuk insert ke database atau API endpoint.
