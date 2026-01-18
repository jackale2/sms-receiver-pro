"""
SMS Receiver Pro - Enhanced CLI Version
═══════════════════════════════════════════════════════════════════════════════
A beautiful command-line tool for receiving free SMS verification codes.

Features:
- 🎨 Beautiful Box-Drawing UI with Colors
- 🐱 Calm Cat ASCII Art
- 🌍 10+ SMS Provider Sources
- 📱 Pagination & Country Filtering
- 🔄 Auto-Refresh & Search
- ⚡ Parallel Provider Fetching
"""

import os
import re
import sys
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple

import requests
from bs4 import BeautifulSoup

# =============================================================================
# CONSTANTS & CONFIG
# =============================================================================

VERSION = "2.0.0"
PAGE_SIZE = 15
REQUEST_TIMEOUT = 12
MAX_WORKERS = 8

# =============================================================================
# AESTHETICS
# =============================================================================

class Colors:
    """ANSI color codes for terminal styling."""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    MAGENTA = '\033[35m'
    WHITE = '\033[97m'
    GREY = '\033[90m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

    @staticmethod
    def gradient(text: str, start_color: str = CYAN, end_color: str = MAGENTA) -> str:
        """Apply color to text."""
        return f"{start_color}{text}{Colors.END}"


class UI:
    """Box-drawing characters and UI elements."""
    # Box drawing
    TL = '╔'  # Top-left
    TR = '╗'  # Top-right
    BL = '╚'  # Bottom-left
    BR = '╝'  # Bottom-right
    H = '═'   # Horizontal
    V = '║'   # Vertical
    ML = '╠'  # Middle-left
    MR = '╣'  # Middle-right
    
    # Simple lines
    LINE = '─'
    DOUBLE_LINE = '═'
    
    # Icons
    CAT = '🐱'
    CHECK = '✓'
    CROSS = '✗'
    ARROW = '→'
    BULLET = '•'
    PHONE = '📱'
    MAIL = '📨'
    GLOBE = '🌍'
    SEARCH = '🔍'
    FILTER = '🔽'
    REFRESH = '🔄'
    SPARK = '⚡'
    
    WIDTH = 64


CALM_CAT = f"""
{Colors.CYAN}      |\\      _,,,---,,_
ZZZzz /,`.-'`'    -.  ;-;;,_
     |,4-  ) )-,_. ,\\ (  `'-'
    '---''(_/--'  `-'\\_){Colors.END}  {Colors.YELLOW}Meow ~ Relax and receive SMS{Colors.END}
"""


COUNTRY_DATA = {
    # Code: (country_key, flag, name)
    '1': ('usa', '🇺🇸', 'United States'),
    '44': ('uk', '🇬🇧', 'United Kingdom'),
    '49': ('germany', '🇩🇪', 'Germany'),
    '33': ('france', '🇫🇷', 'France'),
    '31': ('netherlands', '🇳🇱', 'Netherlands'),
    '48': ('poland', '🇵🇱', 'Poland'),
    '46': ('sweden', '🇸🇪', 'Sweden'),
    '34': ('spain', '🇪🇸', 'Spain'),
    '39': ('italy', '🇮🇹', 'Italy'),
    '43': ('austria', '🇦🇹', 'Austria'),
    '32': ('belgium', '🇧🇪', 'Belgium'),
    '351': ('portugal', '🇵🇹', 'Portugal'),
    '358': ('finland', '🇫🇮', 'Finland'),
    '45': ('denmark', '🇩🇰', 'Denmark'),
    '353': ('ireland', '🇮🇪', 'Ireland'),
    '420': ('czech', '🇨🇿', 'Czech Republic'),
    '40': ('romania', '🇷🇴', 'Romania'),
    '30': ('greece', '🇬🇷', 'Greece'),
    '36': ('hungary', '🇭🇺', 'Hungary'),
    '47': ('norway', '🇳🇴', 'Norway'),
    '41': ('switzerland', '🇨🇭', 'Switzerland'),
    '7': ('russia', '🇷🇺', 'Russia'),
    '380': ('ukraine', '🇺🇦', 'Ukraine'),
    '385': ('croatia', '🇭🇷', 'Croatia'),
    '359': ('bulgaria', '🇧🇬', 'Bulgaria'),
    '86': ('china', '🇨🇳', 'China'),
    '91': ('india', '🇮🇳', 'India'),
    '81': ('japan', '🇯🇵', 'Japan'),
    '82': ('south_korea', '🇰🇷', 'South Korea'),
    '852': ('hong_kong', '🇭🇰', 'Hong Kong'),
    '65': ('singapore', '🇸🇬', 'Singapore'),
    '60': ('malaysia', '🇲🇾', 'Malaysia'),
    '66': ('thailand', '🇹🇭', 'Thailand'),
    '84': ('vietnam', '🇻🇳', 'Vietnam'),
    '62': ('indonesia', '🇮🇩', 'Indonesia'),
    '63': ('philippines', '🇵🇭', 'Philippines'),
    '972': ('israel', '🇮🇱', 'Israel'),
    '971': ('uae', '🇦🇪', 'UAE'),
    '90': ('turkey', '🇹🇷', 'Turkey'),
    '55': ('brazil', '🇧🇷', 'Brazil'),
    '52': ('mexico', '🇲🇽', 'Mexico'),
    '54': ('argentina', '🇦🇷', 'Argentina'),
    '57': ('colombia', '🇨🇴', 'Colombia'),
    '56': ('chile', '🇨🇱', 'Chile'),
    '61': ('australia', '🇦🇺', 'Australia'),
    '64': ('new_zealand', '🇳🇿', 'New Zealand'),
    '27': ('south_africa', '🇿🇦', 'South Africa'),
    '234': ('nigeria', '🇳🇬', 'Nigeria'),
    '254': ('kenya', '🇰🇪', 'Kenya'),
    '20': ('egypt', '🇪🇬', 'Egypt'),
    '212': ('morocco', '🇲🇦', 'Morocco'),
}


def detect_country(number: str) -> Tuple[str, str, str]:
    """Detect country from phone number prefix."""
    num = number.replace(' ', '').replace('-', '').replace('+', '')
    
    # Check longer prefixes first (3, 2, 1 digits)
    for length in [3, 2, 1]:
        prefix = num[:length]
        if prefix in COUNTRY_DATA:
            key, flag, name = COUNTRY_DATA[prefix]
            return key, flag, name
    
    return 'unknown', '🌍', 'Unknown'


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class PhoneNumber:
    """Represents a free SMS phone number."""
    number: str
    country: str
    flag: str
    country_name: str
    source: str
    url: str


@dataclass
class Message:
    """Represents an SMS message."""
    sender: str
    content: str
    time: str
    code: Optional[str] = None


@dataclass
class ProviderResult:
    """Result from a provider fetch."""
    name: str
    numbers: List[PhoneNumber]
    success: bool
    error: Optional[str] = None


# =============================================================================
# SMS PROVIDERS
# =============================================================================

class BaseProvider:
    """Base class for SMS providers."""
    
    NAME = "base"
    BASE_URL = ""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        """Fetch available phone numbers. Override in subclasses."""
        return []
    
    def _parse_number(self, text: str) -> Optional[str]:
        """Extract phone number from text."""
        clean = text.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        match = re.search(r'\+?\d{10,15}', clean)
        if match:
            num = match.group()
            return num if num.startswith('+') else f'+{num}'
        return None
    
    def _create_phone(self, number: str, url: str) -> PhoneNumber:
        """Create PhoneNumber object with country detection."""
        country_key, flag, country_name = detect_country(number)
        return PhoneNumber(
            number=number,
            country=country_key,
            flag=flag,
            country_name=country_name,
            source=self.NAME,
            url=url
        )


class ReceiveSMSSProvider(BaseProvider):
    """receive-smss.com - Primary provider."""
    NAME = "receive-smss.com"
    BASE_URL = "https://receive-smss.com"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/sms/' in href and href != '/sms/':
                    text = link.get_text()
                    num = self._parse_number(text)
                    if num:
                        url = href if href.startswith('http') else self.BASE_URL + href
                        phone = self._create_phone(num, url)
                        if not country_filter or phone.country == country_filter:
                            numbers.append(phone)
        except Exception:
            pass
        return numbers


class ReceiveSMSCCProvider(BaseProvider):
    """receive-sms.cc provider."""
    NAME = "receive-sms.cc"
    BASE_URL = "https://receive-sms.cc"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/phone/' in href or '/number/' in href:
                    text = link.get_text()
                    num = self._parse_number(text)
                    if num:
                        url = href if href.startswith('http') else self.BASE_URL + href
                        phone = self._create_phone(num, url)
                        if not country_filter or phone.country == country_filter:
                            numbers.append(phone)
        except Exception:
            pass
        return numbers


class QuackrProvider(BaseProvider):
    """quackr.io provider."""
    NAME = "quackr.io"
    BASE_URL = "https://quackr.io"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(f"{self.BASE_URL}/temporary-numbers", timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                if '/temporary-numbers/' in link['href']:
                    text = link.get_text()
                    num = self._parse_number(text)
                    if num:
                        url = self.BASE_URL + link['href']
                        phone = self._create_phone(num, url)
                        if not country_filter or phone.country == country_filter:
                            numbers.append(phone)
        except Exception:
            pass
        return numbers


class AnonymSMSProvider(BaseProvider):
    """anonymsms.com provider."""
    NAME = "anonymsms.com"
    BASE_URL = "https://anonymsms.com"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(f"{self.BASE_URL}/en", timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                text = link.get_text()
                num = self._parse_number(text)
                if num and '+' in text:
                    url = self.BASE_URL + link['href']
                    phone = self._create_phone(num, url)
                    if not country_filter or phone.country == country_filter:
                        numbers.append(phone)
        except Exception:
            pass
        return numbers


class SMS24Provider(BaseProvider):
    """sms24.me provider."""
    NAME = "sms24.me"
    BASE_URL = "https://sms24.me/en"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/number/' in href:
                    text = link.get_text()
                    num = self._parse_number(text)
                    if num:
                        url = href if href.startswith('http') else f"https://sms24.me{href}"
                        phone = self._create_phone(num, url)
                        if not country_filter or phone.country == country_filter:
                            numbers.append(phone)
        except Exception:
            pass
        return numbers


class TempNumberProvider(BaseProvider):
    """temp-number.com provider."""
    NAME = "temp-number.com"
    BASE_URL = "https://temp-number.com"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/temp-number/' in href:
                    text = link.get_text()
                    num = self._parse_number(text)
                    if num:
                        url = href if href.startswith('http') else self.BASE_URL + href
                        phone = self._create_phone(num, url)
                        if not country_filter or phone.country == country_filter:
                            numbers.append(phone)
        except Exception:
            pass
        return numbers


class ReceiveSMSOnlineProvider(BaseProvider):
    """receive-sms-online.info provider."""
    NAME = "receive-sms-online.info"
    BASE_URL = "https://receive-sms-online.info"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                text = link.get_text()
                num = self._parse_number(text)
                if num:
                    url = self.BASE_URL + link['href']
                    phone = self._create_phone(num, url)
                    if not country_filter or phone.country == country_filter:
                        numbers.append(phone)
        except Exception:
            pass
        return numbers


class FreePhoneNumProvider(BaseProvider):
    """freephonenum.com provider."""
    NAME = "freephonenum.com"
    BASE_URL = "https://freephonenum.com"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                text = link.get_text()
                num = self._parse_number(text)
                if num:
                    url = self.BASE_URL + link['href']
                    phone = self._create_phone(num, url)
                    if not country_filter or phone.country == country_filter:
                        numbers.append(phone)
        except Exception:
            pass
        return numbers


class SMSReceiveFreeProvider(BaseProvider):
    """smsreceivefree.com provider."""
    NAME = "smsreceivefree.com"
    BASE_URL = "https://smsreceivefree.com"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/number/' in href or '/phone/' in href:
                    text = link.get_text()
                    num = self._parse_number(text)
                    if num:
                        url = href if href.startswith('http') else self.BASE_URL + href
                        phone = self._create_phone(num, url)
                        if not country_filter or phone.country == country_filter:
                            numbers.append(phone)
        except Exception:
            pass
        return numbers


class ReceiveSMSCoProvider(BaseProvider):
    """receivesms.co provider."""
    NAME = "receivesms.co"
    BASE_URL = "https://receivesms.co"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                text = link.get_text()
                num = self._parse_number(text)
                if num:
                    url = self.BASE_URL + link['href']
                    phone = self._create_phone(num, url)
                    if not country_filter or phone.country == country_filter:
                        numbers.append(phone)
        except Exception:
            pass
        return numbers


class GetFreeSMSProvider(BaseProvider):
    """getfreesmsnumber.com provider."""
    NAME = "getfreesmsnumber.com"
    BASE_URL = "https://getfreesmsnumber.com"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(self.BASE_URL, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                text = link.get_text()
                num = self._parse_number(text)
                if num:
                    url = self.BASE_URL + link['href']
                    phone = self._create_phone(num, url)
                    if not country_filter or phone.country == country_filter:
                        numbers.append(phone)
        except Exception:
            pass
        return numbers


class SMSOnlineCoProvider(BaseProvider):
    """sms-online.co provider."""
    NAME = "sms-online.co"
    BASE_URL = "https://sms-online.co"
    
    def get_numbers(self, country_filter: Optional[str] = None) -> List[PhoneNumber]:
        numbers = []
        try:
            resp = self.session.get(f"{self.BASE_URL}/receive-free-sms", timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                text = link.get_text()
                num = self._parse_number(text)
                if num:
                    url = self.BASE_URL + link['href']
                    phone = self._create_phone(num, url)
                    if not country_filter or phone.country == country_filter:
                        numbers.append(phone)
        except Exception:
            pass
        return numbers


# =============================================================================
# MESSAGE FETCHER
# =============================================================================

class MessageFetcher:
    """Fetches SMS messages for a given phone number."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def fetch(self, phone: PhoneNumber) -> List[Message]:
        """Fetch messages for a phone number."""
        messages = []
        clean_num = phone.number.replace('+', '').replace(' ', '').replace('-', '')
        
        try:
            if phone.url:
                messages = self._scrape_messages(phone.url)
            
            # Fallback URLs by source
            if not messages and 'receive-smss.com' in phone.source:
                messages = self._scrape_messages(f"https://receive-smss.com/sms/{clean_num}/")
            
        except Exception:
            pass
        
        return messages
    
    def _scrape_messages(self, url: str) -> List[Message]:
        """Scrape messages from a URL."""
        messages = []
        try:
            resp = self.session.get(url, timeout=REQUEST_TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # Look for table rows or message containers
            for row in soup.find_all('tr')[:20]:
                cols = row.find_all('td')
                if len(cols) >= 2:
                    sender = cols[0].get_text(strip=True)[:25]
                    content = cols[1].get_text(strip=True)
                    time_str = cols[2].get_text(strip=True) if len(cols) > 2 else ''
                    
                    # Extract verification code
                    code_match = re.search(r'\b(\d{4,8})\b', content)
                    code = code_match.group(1) if code_match else None
                    
                    messages.append(Message(
                        sender=sender,
                        content=content,
                        time=time_str,
                        code=code
                    ))
        except Exception:
            pass
        
        return messages


# =============================================================================
# SMS TOOL (CORE)
# =============================================================================

class SMSTool:
    """Core SMS tool that aggregates all providers."""
    
    def __init__(self):
        self.providers: List[BaseProvider] = [
            ReceiveSMSSProvider(),
            ReceiveSMSCCProvider(),
            QuackrProvider(),
            AnonymSMSProvider(),
            SMS24Provider(),
            TempNumberProvider(),
            ReceiveSMSOnlineProvider(),
            FreePhoneNumProvider(),
            SMSReceiveFreeProvider(),
            ReceiveSMSCoProvider(),
            GetFreeSMSProvider(),
            SMSOnlineCoProvider(),
        ]
        self.fetcher = MessageFetcher()
        self.last_results: List[ProviderResult] = []
    
    def fetch_all_numbers(self, country_filter: Optional[str] = None, 
                          progress_callback=None) -> List[PhoneNumber]:
        """Fetch numbers from all providers in parallel."""
        all_numbers = []
        self.last_results = []
        seen = set()
        
        def fetch_provider(provider: BaseProvider) -> ProviderResult:
            try:
                nums = provider.get_numbers(country_filter)
                return ProviderResult(provider.NAME, nums, True)
            except Exception as e:
                return ProviderResult(provider.NAME, [], False, str(e))
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(fetch_provider, p): p for p in self.providers}
            
            for future in as_completed(futures):
                result = future.result()
                self.last_results.append(result)
                
                if progress_callback:
                    progress_callback(result)
                
                for phone in result.numbers:
                    if phone.number not in seen:
                        seen.add(phone.number)
                        all_numbers.append(phone)
        
        return all_numbers


# =============================================================================
# CLI APPLICATION
# =============================================================================

class CLI:
    """Beautiful command-line interface for SMS Receiver Pro."""
    
    def __init__(self):
        self.tool = SMSTool()
        self.numbers: List[PhoneNumber] = []
        self.filtered_numbers: List[PhoneNumber] = []
        self.current_page = 0
        self.country_filter: Optional[str] = None
        self.search_query: str = ""
    
    # ─────────────────────────────────────────────────────────────────────────
    # Display Helpers
    # ─────────────────────────────────────────────────────────────────────────
    
    def clear(self):
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_box_top(self, title: str = ""):
        """Print box top border with optional title."""
        if title:
            pad = UI.WIDTH - len(title) - 4
            print(f"{Colors.CYAN}{UI.TL}{UI.H}{UI.H} {Colors.BOLD}{title}{Colors.END}{Colors.CYAN} {UI.H * pad}{UI.TR}{Colors.END}")
        else:
            print(f"{Colors.CYAN}{UI.TL}{UI.H * (UI.WIDTH - 2)}{UI.TR}{Colors.END}")
    
    def print_box_line(self, text: str, align: str = "left", color: str = ""):
        """Print a line inside a box."""
        # Strip ANSI codes for length calculation
        clean_text = re.sub(r'\033\[[0-9;]*m', '', text)
        padding = UI.WIDTH - 4 - len(clean_text)
        
        if align == "center":
            left_pad = padding // 2
            right_pad = padding - left_pad
            content = f"{' ' * left_pad}{text}{' ' * right_pad}"
        else:
            content = f"{text}{' ' * max(0, padding)}"
        
        c = color if color else Colors.CYAN
        print(f"{c}{UI.V}{Colors.END} {content} {c}{UI.V}{Colors.END}")
    
    def print_box_divider(self):
        """Print a divider line."""
        print(f"{Colors.CYAN}{UI.ML}{UI.H * (UI.WIDTH - 2)}{UI.MR}{Colors.END}")
    
    def print_box_bottom(self):
        """Print box bottom border."""
        print(f"{Colors.CYAN}{UI.BL}{UI.H * (UI.WIDTH - 2)}{UI.BR}{Colors.END}")
    
    def print_simple_line(self, char: str = UI.LINE):
        """Print a simple horizontal line."""
        print(f"{Colors.GREY}{char * UI.WIDTH}{Colors.END}")
    
    # ─────────────────────────────────────────────────────────────────────────
    # Screens
    # ─────────────────────────────────────────────────────────────────────────
    
    def print_header(self):
        """Print the application header."""
        self.clear()
        print(CALM_CAT)
        self.print_box_top(f"{UI.CAT} SMS Receiver Pro v{VERSION}")
        self.print_box_line(f"{UI.SPARK} Free Temporary Phone Numbers for Verification", align="center")
        self.print_box_bottom()
        print()
    
    def print_loading(self):
        """Print loading screen."""
        self.print_header()
        print(f"\n{Colors.YELLOW}{UI.SPARK} Scanning {len(self.tool.providers)} providers for phone numbers...{Colors.END}\n")
    
    def load_numbers(self):
        """Load phone numbers from all providers."""
        self.print_loading()
        
        def on_progress(result: ProviderResult):
            icon = f"{Colors.GREEN}{UI.CHECK}" if result.success else f"{Colors.RED}{UI.CROSS}"
            count = f"{len(result.numbers)} numbers" if result.numbers else "—"
            print(f"  {icon} {Colors.END}{result.name:<25} {Colors.GREY}{count}{Colors.END}")
        
        self.numbers = self.tool.fetch_all_numbers(progress_callback=on_progress)
        self.apply_filters()
        
        # Summary
        success_count = sum(1 for r in self.tool.last_results if r.success)
        total = len(self.tool.last_results)
        
        print()
        self.print_simple_line()
        print(f"\n{Colors.GREEN}{UI.CHECK} Done!{Colors.END} Found {Colors.BOLD}{len(self.numbers)}{Colors.END} numbers from {success_count}/{total} providers.\n")
        
        if not self.numbers:
            print(f"{Colors.YELLOW}⚠ No numbers found. Check your internet connection.{Colors.END}")
            input(f"\n{Colors.GREY}Press Enter to retry...{Colors.END}")
            return False
        
        time.sleep(1)
        return True
    
    def apply_filters(self):
        """Apply country filter and search query."""
        self.filtered_numbers = self.numbers.copy()
        
        if self.country_filter:
            self.filtered_numbers = [n for n in self.filtered_numbers if n.country == self.country_filter]
        
        if self.search_query:
            q = self.search_query.lower()
            self.filtered_numbers = [n for n in self.filtered_numbers 
                                     if q in n.number.lower() or q in n.country_name.lower()]
        
        self.current_page = 0
    
    def get_page_numbers(self) -> List[PhoneNumber]:
        """Get numbers for current page."""
        start = self.current_page * PAGE_SIZE
        end = start + PAGE_SIZE
        return self.filtered_numbers[start:end]
    
    @property
    def total_pages(self) -> int:
        """Get total number of pages."""
        return max(1, (len(self.filtered_numbers) + PAGE_SIZE - 1) // PAGE_SIZE)
    
    def display_numbers_list(self):
        """Display the phone numbers list."""
        self.print_header()
        
        page_nums = self.get_page_numbers()
        
        # Stats line
        active_filters = []
        if self.country_filter:
            data = COUNTRY_DATA.get(self.country_filter, (self.country_filter, '🌍', self.country_filter.title()))
            active_filters.append(f"Country: {data[1]} {data[2]}")
        if self.search_query:
            active_filters.append(f"Search: '{self.search_query}'")
        
        if active_filters:
            print(f"{Colors.YELLOW}{UI.FILTER} Filters: {' | '.join(active_filters)}{Colors.END}")
            print()
        
        # Number list
        print(f"{Colors.BOLD} #    Flag  Number              Source{Colors.END}")
        self.print_simple_line()
        
        if not page_nums:
            print(f"\n{Colors.GREY}  No numbers match your filters. Try [C]learing filters.{Colors.END}\n")
        else:
            start_idx = self.current_page * PAGE_SIZE
            for i, num in enumerate(page_nums):
                idx = start_idx + i + 1
                source_short = num.source[:18]
                print(f"{Colors.CYAN}[{idx:>2}]{Colors.END}  {num.flag}   {Colors.BOLD}{num.number:<18}{Colors.END}  {Colors.GREY}{source_short}{Colors.END}")
        
        # Footer
        print()
        self.print_simple_line()
        
        # Navigation
        nav = []
        if self.current_page > 0:
            nav.append(f"{Colors.BOLD}[P]{Colors.END}rev")
        if self.current_page < self.total_pages - 1:
            nav.append(f"{Colors.BOLD}[N]{Colors.END}ext")
        nav.append(f"{Colors.BOLD}[F]{Colors.END}ilter")
        nav.append(f"{Colors.BOLD}[S]{Colors.END}earch")
        if self.country_filter or self.search_query:
            nav.append(f"{Colors.BOLD}[C]{Colors.END}lear")
        nav.append(f"{Colors.BOLD}[R]{Colors.END}efresh")
        nav.append(f"{Colors.BOLD}[H]{Colors.END}elp")
        nav.append(f"{Colors.BOLD}[Q]{Colors.END}uit")
        
        print(f" {' | '.join(nav)}")
        print(f" {Colors.GREY}Page {self.current_page + 1}/{self.total_pages} | Showing {len(page_nums)}/{len(self.filtered_numbers)} numbers{Colors.END}")
        self.print_simple_line()
    
    def display_messages(self, phone: PhoneNumber):
        """Display messages for a phone number."""
        while True:
            self.print_header()
            
            print(f"{Colors.BOLD}{UI.PHONE} Viewing Messages{Colors.END}")
            print(f"   {phone.flag} {Colors.CYAN}{phone.number}{Colors.END}")
            print(f"   {Colors.GREY}Source: {phone.source}{Colors.END}")
            print()
            
            print(f"{Colors.YELLOW}{UI.REFRESH} Fetching messages...{Colors.END}")
            messages = self.tool.fetcher.fetch(phone)
            
            # Clear the fetching line
            print("\033[1A\033[K", end="")  # Move up and clear line
            
            self.print_simple_line()
            
            if not messages:
                print(f"\n{Colors.GREY}  📭 No messages yet. The inbox is calm and empty.{Colors.END}\n")
            else:
                for msg in messages[:15]:
                    print(f"\n{Colors.BLUE}FROM:{Colors.END} {Colors.BOLD}{msg.sender}{Colors.END}  {Colors.GREY}{msg.time}{Colors.END}")
                    print(f"  {msg.content[:100]}{'...' if len(msg.content) > 100 else ''}")
                    if msg.code:
                        print(f"  {Colors.GREEN}{Colors.BOLD}CODE: {msg.code}{Colors.END}")
            
            print()
            self.print_simple_line()
            print(f" {Colors.BOLD}[R]{Colors.END}efresh Messages | {Colors.BOLD}[B]{Colors.END}ack to List")
            self.print_simple_line()
            
            choice = input(f"\n{Colors.CYAN}{UI.ARROW} Option > {Colors.END}").strip().lower()
            
            if choice == 'b':
                break
            elif choice == 'r':
                continue
    
    def display_help(self):
        """Display help screen."""
        self.print_header()
        
        self.print_box_top("Help & Commands")
        self.print_box_line("")
        self.print_box_line(f"{Colors.BOLD}Navigation:{Colors.END}")
        self.print_box_line(f"  [1-15]  Select a phone number by ID")
        self.print_box_line(f"  [N]     Next page of numbers")
        self.print_box_line(f"  [P]     Previous page")
        self.print_box_line("")
        self.print_box_line(f"{Colors.BOLD}Filtering:{Colors.END}")
        self.print_box_line(f"  [F]     Filter by country")
        self.print_box_line(f"  [S]     Search numbers")
        self.print_box_line(f"  [C]     Clear all filters")
        self.print_box_line("")
        self.print_box_line(f"{Colors.BOLD}Other:{Colors.END}")
        self.print_box_line(f"  [R]     Refresh / reload all numbers")
        self.print_box_line(f"  [H]     Show this help screen")
        self.print_box_line(f"  [Q]     Quit application")
        self.print_box_line("")
        self.print_box_bottom()
        
        input(f"\n{Colors.GREY}Press Enter to continue...{Colors.END}")
    
    def display_country_filter(self):
        """Display country filter selection."""
        self.print_header()
        
        # Get available countries from current numbers
        countries = {}
        for num in self.numbers:
            if num.country not in countries:
                countries[num.country] = (num.flag, num.country_name, 0)
            key, flag, name, count = num.country, *countries[num.country]
            countries[num.country] = (flag, name, count + 1)
        
        print(f"{Colors.BOLD}{UI.FILTER} Filter by Country{Colors.END}\n")
        self.print_simple_line()
        
        # Sort by count
        sorted_countries = sorted(countries.items(), key=lambda x: x[1][2], reverse=True)
        
        for i, (code, (flag, name, count)) in enumerate(sorted_countries[:15], 1):
            print(f"{Colors.CYAN}[{i:>2}]{Colors.END}  {flag}  {name:<20}  {Colors.GREY}({count} numbers){Colors.END}")
        
        print()
        self.print_simple_line()
        print(f" {Colors.BOLD}[0]{Colors.END} Show all countries | {Colors.BOLD}[B]{Colors.END}ack")
        self.print_simple_line()
        
        choice = input(f"\n{Colors.CYAN}{UI.ARROW} Select country > {Colors.END}").strip().lower()
        
        if choice == 'b':
            return
        elif choice == '0':
            self.country_filter = None
            self.apply_filters()
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(sorted_countries):
                self.country_filter = sorted_countries[idx][0]
                self.apply_filters()
    
    def display_search(self):
        """Display search input."""
        self.print_header()
        
        print(f"{Colors.BOLD}{UI.SEARCH} Search Phone Numbers{Colors.END}\n")
        print(f"{Colors.GREY}Enter a phone number, country name, or partial match.{Colors.END}")
        print(f"{Colors.GREY}Leave empty to clear search.{Colors.END}\n")
        
        query = input(f"{Colors.CYAN}{UI.ARROW} Search > {Colors.END}").strip()
        self.search_query = query
        self.apply_filters()
    
    # ─────────────────────────────────────────────────────────────────────────
    # Main Loop
    # ─────────────────────────────────────────────────────────────────────────
    
    def run(self):
        """Main application loop."""
        # Initial load
        while not self.load_numbers():
            pass
        
        while True:
            self.display_numbers_list()
            
            choice = input(f"\n{Colors.CYAN}{UI.ARROW} Select number or option > {Colors.END}").strip().lower()
            
            if choice == 'q':
                print(f"\n{Colors.HEADER}Bye bye! Have a lovely day! 😸{Colors.END}\n")
                break
            
            elif choice == 'r':
                self.country_filter = None
                self.search_query = ""
                while not self.load_numbers():
                    pass
            
            elif choice == 'n':
                if self.current_page < self.total_pages - 1:
                    self.current_page += 1
            
            elif choice == 'p':
                if self.current_page > 0:
                    self.current_page -= 1
            
            elif choice == 'f':
                self.display_country_filter()
            
            elif choice == 's':
                self.display_search()
            
            elif choice == 'c':
                self.country_filter = None
                self.search_query = ""
                self.apply_filters()
            
            elif choice == 'h':
                self.display_help()
            
            elif choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(self.filtered_numbers):
                    self.display_messages(self.filtered_numbers[idx])
                else:
                    print(f"{Colors.RED}Invalid number ID!{Colors.END}")
                    time.sleep(0.5)


# =============================================================================
# ENTRY POINT
# =============================================================================

def main():
    """Application entry point."""
    try:
        cli = CLI()
        cli.run()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.HEADER}Interrupted! Bye bye! 😸{Colors.END}\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}An error occurred: {e}{Colors.END}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
        sys.exit(1)


if __name__ == "__main__":
    main()
