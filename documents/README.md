# 🤖 AI-Driven Testing Framework

**Automated UI and Functionality Testing for Preprod vs Production**

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A comprehensive, AI-powered testing framework that compares preprod and production environments using computer vision, functional testing, and optional LLM analysis.

---

## 📋 Table of Contents

- [Features](#-features)
- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Documentation](#-documentation)

---

## ✨ Features

### Visual Testing
- 📸 Full-page screenshot capture
- 🔍 Structural Similarity Index (SSIM) comparison
- 🎯 Difference highlighting with visual markers
- ⚙️ Configurable similarity thresholds

### Functional Testing
- ⚡ Page load time measurement
- 🔗 Link validation and broken link detection
- 📝 Form element detection
- 🐛 JavaScript console error checking
- 📊 Performance metrics (Navigation Timing API)
- 🧩 Element presence validation

### AI Analysis (Optional)
- 🧠 Intelligent difference analysis using OpenAI GPT-4
- ⚠️ Risk assessment (High/Medium/Low)
- 💡 Actionable recommendations
- 📈 Impact analysis

### Reporting
- 📄 Beautiful HTML reports with screenshots
- 📊 Excel spreadsheets for stakeholders
- 📋 JSON exports for CI/CD integration
- 🖼️ Side-by-side visual comparisons

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure URLs

Edit `config/.env`:

```env
PREPROD_URL=https://your-preprod-url.com
PROD_URL=https://your-production-url.com
```

### 3. Run Tests

```bash
# Quick example test
python tests/example_test.py

# Full test suite
python main.py
```

### 4. View Results

```bash
explorer reports
```

Open the HTML file to see beautiful visual reports!

---

## 📁 Project Structure

```
ai-testing-framework/
├── main.py                      # Main test execution script
├── requirements.txt             # Python dependencies
├── .gitignore                   # Git ignore rules
│
├── config/                      # Configuration
│   ├── __init__.py
│   ├── config.py                # Configuration management
│   ├── .env                     # Your environment settings
│   └── .env.example             # Environment template
│
├── src/                         # Core framework modules
│   ├── __init__.py
│   ├── browser_manager.py       # Browser automation (Selenium)
│   ├── page_crawler.py          # Website page discovery
│   ├── visual_comparator.py     # Screenshot comparison (OpenCV)
│   ├── functional_tester.py     # Functional testing suite
│   ├── ai_analyzer.py           # AI-powered analysis
│   └── report_generator.py      # Report generation (HTML/Excel/JSON)
│
├── tests/                       # Test files
│   ├── __init__.py
│   └── example_test.py          # Example test script
│
├── documents/                   # Documentation
│   ├── README.md                # Full documentation
│   ├── QUICKSTART.md            # 5-minute quick start
│   ├── IMPLEMENTATION_GUIDE.md  # Detailed guide
│   ├── WORKFLOW.md              # Visual workflow diagrams
│   └── COMMANDS.md              # Command reference
│
├── screenshots/                 # Generated screenshots (auto-created)
│   ├── preprod/                 # Preprod screenshots
│   ├── prod/                    # Production screenshots
│   └── diff/                    # Difference highlights
│
├── reports/                     # Test reports (auto-created)
│   ├── report_*.html            # HTML reports
│   ├── report_*.xlsx            # Excel reports
│   └── report_*.json            # JSON exports
│
└── logs/                        # Execution logs (auto-created)
    ├── preprod/
    ├── prod/
    └── diff/
```

---

## 💻 Installation

### Prerequisites

- Python 3.8 or higher
- Chrome or Firefox browser
- (Optional) OpenAI API key for AI analysis

### Step-by-Step

1. **Clone or download this project**

2. **Install Python packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   # Copy example config
   copy config\.env.example config\.env
   
   # Edit config with your URLs
   notepad config\.env
   ```

4. **Run your first test:**
   ```bash
   python tests/example_test.py
   ```

---

## ⚙️ Configuration

### Environment Variables (`config/.env`)

```env
# Required URLs
PREPROD_URL=https://preprod.example.com
PROD_URL=https://prod.example.com

# Optional: AI API Keys
OPENAI_API_KEY=your_openai_api_key_here

# Browser Settings
BROWSER=chrome                          # chrome or firefox
HEADLESS=True                           # True for invisible browser
IMPLICIT_WAIT=10                        # Wait time in seconds

# Test Thresholds
IMAGE_SIMILARITY_THRESHOLD=0.95         # 95% similarity required
PERFORMANCE_THRESHOLD_MS=2000           # Max 2 seconds load time
```

### Adjusting Thresholds

- **Visual Similarity:** `0.95` (strict) to `0.85` (lenient)
- **Performance:** Maximum acceptable page load time in milliseconds
- **Wait Time:** How long to wait for page elements to load

---

## 🎯 Usage

### Basic Commands

```bash
# Run full test suite
python main.py

# Run quick example test
python tests/example_test.py

# View generated reports
explorer reports

# View screenshots
explorer screenshots

# Edit configuration
notepad config\.env
```

### Custom Page Testing

Edit `main.py` (around line 167) to test specific pages:

```python
pages_to_test = [
    ('/', preprod_base, prod_base),
    ('/about', f"{preprod_base}/about", f"{prod_base}/about"),
    ('/contact', f"{preprod_base}/contact", f"{prod_base}/contact"),
    # Add your custom pages here
]
```

### Enable AI Analysis

1. Get an OpenAI API key from https://platform.openai.com/
2. Add to `config/.env`:
   ```env
   OPENAI_API_KEY=sk-your-actual-key-here
   ```
3. Run tests - AI analysis will happen automatically!

---

## 📚 Documentation

Comprehensive documentation is available in the `documents/` folder:

- **[QUICKSTART.md](documents/QUICKSTART.md)** - Get started in 5 minutes
- **[IMPLEMENTATION_GUIDE.md](documents/IMPLEMENTATION_GUIDE.md)** - Step-by-step implementation
- **[WORKFLOW.md](documents/WORKFLOW.md)** - Visual workflow diagrams
- **[COMMANDS.md](documents/COMMANDS.md)** - All available commands
- **[SIMPLE_COMMANDS.txt](SIMPLE_COMMANDS.txt)** - Quick command reference

---

## 📊 What Gets Tested

| Category | Tests |
|----------|-------|
| **Visual** | Screenshots, SSIM comparison, Diff highlighting |
| **Functional** | Page load, Links, Forms, Console errors |
| **Performance** | DOM ready time, Load time, Response time |
| **Elements** | Navigation, Main content, Footer presence |
| **AI Analysis** | Difference analysis, Risk assessment, Recommendations |

---

## 🎨 Sample Report

After running tests, you'll get:

- **HTML Report:** Beautiful visual report with screenshots
- **Excel Report:** Tabular data for stakeholders
- **JSON Report:** Machine-readable data for CI/CD

Example HTML report features:
- ✅ Pass/Fail status badges
- 📊 Summary dashboard
- 🖼️ Side-by-side screenshots
- 🔴 Highlighted differences
- 📈 Performance metrics
- 🧠 AI analysis (if enabled)

---

## 🔧 Troubleshooting

### Common Issues

**Issue:** Module not found errors
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Issue:** Screenshots are blank
```bash
# Solution: Disable headless mode in config/.env
HEADLESS=False
```

**Issue:** Chrome driver not found
```bash
# Solution: Update webdriver-manager
pip install --upgrade webdriver-manager
```

**Issue:** Tests failing with minor differences
```bash
# Solution: Lower the similarity threshold in config/.env
IMAGE_SIMILARITY_THRESHOLD=0.90
```

---

## 🤝 Contributing

This framework is designed to be extensible. Feel free to:

- Add new test types
- Improve reporting
- Enhance AI analysis
- Add support for more browsers

---

## 📄 License

This project is provided as-is for testing purposes.

---

## 🙏 Acknowledgments

Built with:
- [Selenium](https://www.selenium.dev/) - Browser automation
- [OpenCV](https://opencv.org/) - Computer vision
- [scikit-image](https://scikit-image.org/) - SSIM algorithm
- [OpenAI](https://openai.com/) - AI analysis
- [Pandas](https://pandas.pydata.org/) - Data analysis
- [Jinja2](https://jinja.palletsprojects.com/) - Template rendering

---

## 📞 Support

For issues or questions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review documentation in `documents/` folder
3. Check error logs in `logs/` directory

---

**Made with ❤️ for QA Engineers**

Happy Testing! 🚀
