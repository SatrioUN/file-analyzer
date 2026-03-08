# 🛡️ FILE ANALYZER - Advanced Security Analysis Tool
╔══════════════════════════════════════════════════════════╗
║ ███████╗██╗██╗ ███████╗ ║
║ ██╔════╝██║██║ ██╔════╝ ║
║ █████╗ ██║██║ █████╗ ║
║ ██╔══╝ ██║██║ ██╔══╝ ║
║ ██║ ██║███████╗███████╗ ║
║ ╚═╝ ╚═╝╚══════╝╚══════╝ ║
╠══════════════════════════════════════════════════════════╣
║ POWER FULL ANALYZER v3.0.0 ║
║ Advanced Security Analysis Tool ║
║ Inspired by SatrioUN Security Researcher ║
╚══════════════════════════════════════════════════════════╝


**Created with ❤️ by SatrioUN Security Researcher**

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/version-3.0.0-orange)]()
[![GitHub Stars](https://img.shields.io/github/stars/satrioun/file-analyzer?style=social)](https://github.com/satrioun/file-analyzer)

</div>

## 📋 **Deskripsi**

**FILE ANALYZER** adalah tools keamanan canggih untuk menganalisis file dan mendeteksi informasi sensitif seperti:
- 🔑 API Keys & Tokens
- 💳 Credit Card Numbers
- 🔐 Private Keys & Certificates
- 🆔 Student IDs (NIM)
- 🔢 Database Credentials
- 📝 Passwords
- Dan masih banyak lagi!

Dibangun dengan arsitektur modular terinspirasi dari **ParamSpider**, tools ini mampu menganalisis berbagai jenis file dengan akurasi tinggi dan false positive minimal.

---

## ✨ **Fitur Utama**

| Fitur | Deskripsi |
|-------|-----------|
| 🚀 **Multi-format Analysis** | PDF, DOCX, XLSX, TXT, JSON, YAML, PY, JS, EXE, DLL, dan lainnya |
| 🎯 **Akurasi Tinggi** | Validasi Luhn untuk credit card, entropy analysis untuk API keys |
| 📊 **Risk Assessment** | Skor risiko (0-999) dengan level LOW, MEDIUM, HIGH, CRITICAL |
| 📁 **Batch Processing** | Scan seluruh direktori rekursif |
| 💾 **Smart Caching** | Cache hasil analisis untuk performa lebih cepat |
| 🎨 **Multiple Output** | JSON, HTML, TXT, CSV |
| 🔍 **Deep Scan** | Analisis mendalam untuk file mencurigakan |
| 🧩 **Modular Design** | Mudah menambahkan detector baru |

---

## 🚀 **Cara Install**

### **Persyaratan Sistem**
- Python 3.8 atau lebih baru
- Windows/Linux/macOS
- Minimal 512MB RAM

### **Instalasi Cepat**

```bash
# 1. Clone repository
git clone https://github.com/satrioun/file-analyzer.git
cd file-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Test instalasi
python main.py --version

# Analisis file dengan output default (JSON)
python main.py -f "file.pdf"

# Analisis dengan output human-readable
python main.py -f "file.pdf" --format txt --verbose

# Simpan hasil ke file
python main.py -f "file.pdf" -o report.json

# Lihat semua opsi
python main.py --help

# 1. Analisis file PDF akademik (seperti tugas kuliah)
python main.py -f "FILE.pdf & ext lainnya" --format txt --verbose

# 2. Analisis file konfigurasi (.env, .json)
python main.py -f "config.env" --format html -o env_report.html
python main.py -f "settings.json" --format txt

# 3. Analisis file kode sumber
python main.py -f "app.py" --deep --format txt
python main.py -f "database.js" --verbose

# 4. Analisis file dokumen
python main.py -f "laporan.docx" --format txt
python main.py -f "data.xlsx" --format csv -o excel_data.csv

# 5. Analisis file binary (executable)
python main.py -f "program.exe" --binary --format txt --verbose

# 6. Analisis private key
python main.py -f "id_rsa" --format html -o key_report.html

# 7. Scan seluruh folder
python main.py -d "C:\Users\rio\Documents" --format csv -o all_files.csv

# 8. Deep scan dengan custom entropy
python main.py -f "suspicious.bin" --deep --entropy 7.5 --format txt

# Generate HTML report
python main.py -f "QUIS GRAFIKA KOMPUTER.pdf" --format html -o laporan.html

# Buka di browser
start laporan.html

# Untuk multiple files
python main.py -d "folder" --format html -o semua_laporan.html

## Opsi Lengkap

| Opsi | Deskripsi | Default |
|-----|-----------|---------|
| `-f`, `--file` | File target untuk dianalisis | - |
| `-d`, `--directory` | Direktori untuk scan secara rekursif | - |
| `--deep` | Mengaktifkan deep analysis (analisis lebih teliti dan mendalam) | `False` |
| `--binary` | Memaksa analisis menggunakan mode binary | `False` |
| `--entropy` | Menentukan threshold entropi untuk deteksi | `7.0` |
| `-o`, `--output` | Menyimpan hasil laporan ke file | - |
| `--format` | Format output laporan: `json`, `html`, `txt`, `csv` | `json` |
| `--quiet` | Menyembunyikan output selain error | `False` |
| `--verbose` | Menampilkan output yang lebih detail | `False` |
| `--timeout` | Batas waktu analisis dalam detik | `300` |
| `--no-cache` | Menonaktifkan mekanisme caching | `False` |
| `--threads` | Jumlah thread yang digunakan saat analisis | `4` |
| `--exclude` | Pola file atau direktori yang akan diabaikan | - |
| `--min-risk` | Level risiko minimum yang akan ditampilkan (`low`, `medium`, `high`) | `low` |
| `--version` | Menampilkan versi aplikasi | - |

### JSON Format (Default)

Contoh output:

```json
{
  "file": "C:\\file.pdf",
  "name": "file.pdf",
  "risk_level": "LOW",
  "risk_score": 1,
  "findings": [
    {
      "type": "STUDENT_ID",
      "count": 3,
      "risk_weight": 1,
      "examples": [
        "2023510001",
        "2103410089"
      ]
    }
  ]
}

##Text Format (Human Readable)
text

============================================================
FILE ANALYZER REPORT
============================================================
Generated: 2026-03-08 06:00:20

[1] file.pdf
    Risk: LOW (1)
    Findings: 1
    Time: 0.70s

    Penjelasan Kolom
Kolom	Deskripsi
File	Nama file yang dianalisis
Risk Level	Level risiko keseluruhan (LOW, MEDIUM, HIGH, CRITICAL)
Risk Score	Skor numerik hasil kalkulasi dari semua temuan
Findings	Jumlah jenis temuan yang terdeteksi
Size	Ukuran file dalam byte
Analysis Time	Waktu yang dibutuhkan untuk analisis
Detection Patterns

Tool ini mendeteksi berbagai pattern data sensitif menggunakan regex, struktur token, validasi algoritma, dan entropy analysis.

Pattern	Contoh	Risk Weight	Keterangan
CREDIT_CARD	4111-1111-1111-1111	35	Validasi menggunakan algoritma Luhn
PRIVATE_KEY	-----BEGIN RSA PRIVATE KEY-----	45	CRITICAL – private key terdeteksi
API_KEY	sk-12345678901234567890123456789012	25	Deteksi menggunakan entropy check
AWS_KEY	AKIAIOSFODNN7EXAMPLE	40	Kredensial AWS berisiko tinggi
PASSWORD	password = "secret123"	30	Deteksi berbasis konteks
STUDENT_ID	2023510001	1	Risiko rendah
JWT_TOKEN	eyJhbGciOiJIUzI1NiIs...	20	Validasi struktur token
MD5_HASH	5d41402abc4b2a76b9719d911017c592	2	Risiko rendah
Supported File Types

Tool ini mendukung berbagai tipe file untuk analisis.

Text Files
.txt, .md, .json, .yaml, .yml, .xml, .ini, .cfg, .conf, .env, .log
Source Code
.py, .js, .java, .php, .rb, .go, .rs, .cpp, .c, .h, .cs, .swift
Documents
.pdf, .docx, .doc, .xlsx, .xls, .pptx, .ppt, .odt, .ods, .odp
Config & Security Files
.pem, .key, .ppk, .crt, .cer, .pfx, .p12, .ovpn, .rdp, .kdbx
Binary & Executable
.exe, .dll, .so, .dylib, .bin, .dat, .img
Web Files
.html, .htm, .css, .scss, .less, .vue, .jsx, .tsx
Database Files
.sql, .db, .sqlite, .mdb, .accdb

# Test dengan file contoh
echo "Test NIM: 2023510001" > test.txt
python main.py -f test.txt --format txt

# Test dengan credit card dummy (harusnya tidak terdeteksi)
echo "4111111111111111" > cc_test.txt
python main.py -f cc_test.txt --format txt

# Test dengan API key dummy
echo "sk_test_51MqXjSDFGHJKL1234567890" > api_test.txt
python main.py -f api_test.txt --format txt

# Benchmark performa
python main.py -d "test_files" --format csv -o benchmark.csv

📈 Performance
Ukuran File	Waktu Analisis	Mode
< 1 MB	< 0.5 detik	Normal
1-10 MB	0.5-2 detik	Normal
10-100 MB	2-10 detik	Normal
> 100 MB	10-30 detik	Sampling

Dengan Deep Scan:
Ukuran File	Waktu Analisis
< 1 MB	1-2 detik
1-10 MB	2-5 detik
10-100 MB	5-20 detik

Logs

Logs disimpan di logs/file_analyzer.log
bash

# Lihat logs
cat logs/file_analyzer.log

# Tail logs (real-time)
tail -f logs/file_analyzer.log

## 📜 License

Proyek ini menggunakan **MIT License**.  
Silakan gunakan, modifikasi, dan distribusikan sesuai kebutuhan.

### MIT License

MIT License

Copyright (c) 2026 SatrioUN Security Researcher

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


---

---

##👨‍💻 Author

**SatrioUN Security Researcher**

- 🔗 GitHub: https://github.com/satrioun  
- 📧 Email: usatrio55@gmail.com  
 
Feel free to open issues, submit pull requests, or contact me for collaboration related to **security research, static analysis tools, and data leakage detection**.

╔══════════════════════════════════════════════════════════╗
║     Terima Kasih Telah Menggunakan File Analyzer        ║
║           Keep Learning, Keep Securing!                 ║
╚══════════════════════════════════════════════════════════╝
