<p align="center">
  <img src="screenshots/main_interface.png" alt="SMS Receiver Pro" width="600">
</p>

<h1 align="center">📱 SMS Receiver Pro</h1>

<p align="center">
  <strong>A beautiful command-line tool for receiving free SMS verification codes</strong>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#screenshots">Screenshots</a> •
  <a href="#supported-countries">Countries</a> •
  <a href="#contributing">Contributing</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.7+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg" alt="Platform">
  <img src="https://img.shields.io/badge/Version-2.0.0-orange.svg" alt="Version">
</p>

---

## ✨ Features

- 🐱 **Beautiful CLI Interface** - Box-drawing UI with colorful output and a calm cat mascot
- 🌍 **12+ SMS Providers** - Aggregates numbers from multiple free SMS services
- 📱 **50+ Countries** - Phone numbers from USA, UK, Germany, France, and many more
- 🔍 **Smart Search** - Filter numbers by country or search by phone number
- ⚡ **Parallel Fetching** - Fast concurrent fetching from all providers
- 🔄 **Auto-Refresh** - Easily refresh to get updated messages
- 📋 **Code Extraction** - Automatically highlights verification codes from messages
- 📄 **Pagination** - Navigate through large lists of numbers easily

## 📦 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Quick Install

```bash
# Clone the repository
git clone https://github.com/yourusername/sms-receiver-pro.git
cd sms-receiver-pro

# Install dependencies
pip install -r requirements.txt

# Run the application
python sms_gui.py
```

### Manual Installation

```bash
# Install required packages directly
pip install requests beautifulsoup4

# Download and run
python sms_gui.py
```

## 🚀 Usage

### Running the Application

```bash
python sms_gui.py
```

### Keyboard Commands

| Key | Action |
|-----|--------|
| `1-15` | Select a phone number by its ID |
| `N` | Go to next page |
| `P` | Go to previous page |
| `F` | Filter by country |
| `S` | Search phone numbers |
| `C` | Clear all filters |
| `R` | Refresh / reload all numbers |
| `H` | Show help screen |
| `Q` | Quit application |

### Viewing Messages

1. Run the application
2. Wait for phone numbers to load from all providers
3. Enter the number ID (e.g., `1`, `5`, `12`) to view messages
4. Press `R` to refresh messages, `B` to go back

## 📸 Screenshots

### Main Interface
<p align="center">
  <img src="screenshots/main_interface.png" alt="Main Interface" width="600">
</p>

*Browse available phone numbers from 12+ providers with pagination support*

### Viewing Messages
<p align="center">
  <img src="screenshots/messages_view.png" alt="Messages View" width="600">
</p>

*View incoming SMS messages with automatic verification code highlighting*

### Country Filter
<p align="center">
  <img src="screenshots/country_filter.png" alt="Country Filter" width="600">
</p>

*Filter phone numbers by country with count statistics*

## 🌍 Supported Countries

| Region | Countries |
|--------|-----------|
| **North America** | 🇺🇸 USA, 🇨🇦 Canada, 🇲🇽 Mexico |
| **Europe** | 🇬🇧 UK, 🇩🇪 Germany, 🇫🇷 France, 🇳🇱 Netherlands, 🇪🇸 Spain, 🇮🇹 Italy, 🇵🇱 Poland, 🇸🇪 Sweden, 🇦🇹 Austria, 🇧🇪 Belgium, 🇵🇹 Portugal, 🇫🇮 Finland, 🇩🇰 Denmark, 🇮🇪 Ireland, 🇨🇿 Czech Republic, 🇷🇴 Romania, 🇬🇷 Greece, 🇭🇺 Hungary, 🇳🇴 Norway, 🇨🇭 Switzerland, 🇭🇷 Croatia, 🇧🇬 Bulgaria |
| **Asia** | 🇨🇳 China, 🇮🇳 India, 🇯🇵 Japan, 🇰🇷 South Korea, 🇭🇰 Hong Kong, 🇸🇬 Singapore, 🇲🇾 Malaysia, 🇹🇭 Thailand, 🇻🇳 Vietnam, 🇮🇩 Indonesia, 🇵🇭 Philippines, 🇮🇱 Israel, 🇦🇪 UAE, 🇹🇷 Turkey |
| **South America** | 🇧🇷 Brazil, 🇦🇷 Argentina, 🇨🇴 Colombia, 🇨🇱 Chile |
| **Oceania** | 🇦🇺 Australia, 🇳🇿 New Zealand |
| **Africa** | 🇿🇦 South Africa, 🇳🇬 Nigeria, 🇰🇪 Kenya, 🇪🇬 Egypt, 🇲🇦 Morocco |
| **Eastern Europe** | 🇷🇺 Russia, 🇺🇦 Ukraine |

## 📡 SMS Providers

The tool aggregates phone numbers from these free SMS services:

- receive-smss.com
- receive-sms.cc
- quackr.io
- anonymsms.com
- sms24.me
- temp-number.com
- receive-sms-online.info
- freephonenum.com
- smsreceivefree.com
- receivesms.co
- getfreesmsnumber.com
- sms-online.co

## ⚠️ Disclaimer

This tool is intended for **educational and testing purposes only**. Please use responsibly:

- ❌ Do not use for illegal activities
- ❌ Do not use to bypass security for malicious purposes
- ✅ Use for testing your own applications
- ✅ Use for learning about SMS verification systems

The developers are not responsible for any misuse of this tool.

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Ideas for Contributions

- Add more SMS providers
- Improve message parsing
- Add clipboard copy functionality
- Create a GUI version
- Add notification system

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 💖 Support

If you find this project useful, please consider:

- ⭐ Giving it a star on GitHub
- 🐛 Reporting bugs and issues
- 💡 Suggesting new features
- 🔀 Contributing code

---

<p align="center">
  Made with ❤️ and 🐱 by the community
</p>

<p align="center">
  <i>"Meow ~ Relax and receive SMS"</i>
</p>
