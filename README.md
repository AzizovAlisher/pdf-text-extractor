# ✨ PDF Text Extractor

> Transform your PDF documents into editable text instantly

A professional web application for extracting text from PDF documents, including scanned files, multi-page documents, and complex layouts with tables and charts.

## 🌟 Features

- 🚀 **Fast Processing** - Documents ready in seconds
- 🎯 **High Accuracy** - Preserves tables, formatting, and structure
- 🔒 **Secure** - Files processed in real-time, never stored
- 📄 **Multi-page Support** - Handle documents of any size
- 📊 **Table Extraction** - Preserves data structures
- 📝 **Multiple Formats** - Output as Markdown or Plain Text

## 🎯 Perfect For

- 📋 Reports & Invoices
- 📊 Financial Documents
- 📚 Books & Manuals
- 📑 Contracts & Forms
- 🏢 Business Documents
- 📄 Scanned PDFs

## 🚀 Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

Visit `http://localhost:8501` in your browser.

## 📦 Deployment

This app is designed to be deployed on Streamlit Cloud:

1. Fork or clone this repository
2. Sign in to [share.streamlit.io](https://share.streamlit.io)
3. Create a new app pointing to your repository
4. Set `app.py` as the main file
5. Deploy!

### Environment Variables

Optionally set your own API key in Streamlit Cloud secrets:

```toml
OPENROUTER_API_KEY = "your-api-key-here"
```

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **PDF Processing**: PyMuPDF
- **OCR**: Advanced AI vision models

## 📝 Usage

1. Upload a PDF file (any size, any number of pages)
2. Choose output format (Markdown or Plain Text)
3. Click "Extract Text Now"
4. Preview and download your results

## 🔒 Privacy & Security

- Files are processed in real-time and immediately deleted
- No data is stored or logged
- All processing happens securely
- Your documents stay private

## 📄 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

---

Made with ❤️ for better document processing
