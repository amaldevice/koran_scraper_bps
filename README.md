# Intelligent News Scraper for BPS

An AI-powered newspaper article extraction system using LangChain and Azure OpenAI to automate the collection and categorization of regional news from PDF sources. This project is specifically designed to support statistical news monitoring operations at BPS (Badan Pusat Statistik).

## 🚀 Key Features

- **Intelligent PDF Extraction**: Uses `PyMuPDF` (Fitz) to reliably load and process digital newspaper clippings.
- **LLM-Powered Analysis**: Leverages `Azure OpenAI` and `LangChain` to identify article boundaries, headlines, and full content.
- **Automated Categorization**: Automatically classifies news into 11 categories (Politik, Ekonomi, Olahraga, Sosial, Kesehatan, Pendidikan, Hukum, Lingkungan, Teknologi, Budaya, Lainnya).
- **Structured Data Output**: Uses `Pydantic` to ensure data integrity and provides results in multiple formats:
  - **Structured JSON**: Detailed model-validated data.
  - **Simple JSON**: Flat title-content format for legacy support.
  - **CSV**: Spreadsheet-ready format for direct dashboard intake.
- **Metadata Intelligence**: Automatically extracts publication source (e.g., Gorontalo Post) and dates from file naming conventions.

## 🛠️ Tech Stack

- **Language**: Python 3.10+
- **AI Framework**: LangChain
- **LLM Provider**: Azure OpenAI
- **PDF Processing**: PyMuPDF
- **Validation**: Pydantic v2
- **Environment**: Dotenv for secure credential management

## 📦 Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/amaldevice/koran_scraper_bps.git
   cd koran_scraper_bps
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables (copy from `.env.example`):
   ```env
   AZURE_OPENAI_ENDPOINT=your_endpoint
   AZURE_OPENAI_API_KEY=your_key
   ```

## 📋 Usage

Simply place your PDF newspaper clippings in the root directory and run the main extraction script:

```bash
python langchain_extract.py
```

Results will be saved in the `./output` directory.

## 🏛️ Institutional Impact

This tool replaces manual news monitoring at BPS, converting unstructured regional newspapers into structured socioeconomic narratives. The resulting data feeds directly into internal monitoring dashboards, enabling data-driven tracking of regional public sentiment and policy impact.

---
**Developed by Amalan Fadil Gaib**
