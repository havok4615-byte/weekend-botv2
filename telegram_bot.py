#!/usr/bin/env python3
"""
Weekend Deal Bot - Telegram Bot mit /pull Commands
Hosted on Railway.app (free tier)
"""

import requests
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import time
import threading
import schedule
import re

# ============== CONFIG ==============
TELEGRAM_BOT_TOKEN = "7628053426:AAF7NdxMCbrGbVS4ErAk_lIjq_K8s-wcYpk"
TELEGRAM_CHAT_ID = "7817605220"

ORIGIN = "OTP"  # Bucharest
MAX_RESULTS = 10

# Country mappings for filter
COUNTRY_CODES = {
    "germany": ["BER", "FRA", "MUC", "DUS", "CGN", "STR", "HAM", "DTM", "FMM", "NUE", "HHN", "FDH"],
    "deutschland": ["BER", "FRA", "MUC", "DUS", "CGN", "STR", "HAM", "DTM", "FMM", "NUE", "HHN", "FDH"],
    "italy": ["FCO", "MXP", "BGY", "VCE", "TSF", "BLQ", "NAP", "PSA", "FLR", "TRN", "GOA", "BRI", "BDS", "CTA", "PMO", "AHO", "SUF", "PSR"],
    "italien": ["FCO", "MXP", "BGY", "VCE", "TSF", "BLQ", "NAP", "PSA", "FLR", "TRN", "GOA", "BRI", "BDS", "CTA", "PMO", "AHO", "SUF", "PSR"],
    "spain": ["BCN", "MAD", "AGP", "VLC", "SVQ", "ALC", "PMI", "TFS", "LPA", "IBZ"],
    "spanien": ["BCN", "MAD", "AGP", "VLC", "SVQ", "ALC", "PMI", "TFS", "LPA", "IBZ"],
    "greece": ["ATH", "SKG", "HER", "RHO", "CFU", "CHQ", "JMK", "JTR", "ZTH"],
    "griechenland": ["ATH", "SKG", "HER", "RHO", "CFU", "CHQ", "JMK", "JTR", "ZTH"],
    "uk": ["LTN", "STN", "LGW", "LHR", "MAN", "BHX", "BRS", "EDI", "GLA", "LPL"],
    "england": ["LTN", "STN", "LGW", "LHR", "MAN", "BHX", "BRS", "EDI", "GLA", "LPL"],
    "france": ["CDG", "ORY", "BVA", "LYS", "MRS", "NCE", "BOD"],
    "frankreich": ["CDG", "ORY", "BVA", "LYS", "MRS", "NCE", "BOD"],
    "balkans": ["SOF", "VAR", "BEG", "SKP", "TIA", "PRN", "SJJ", "ZAG", "DBV", "SPU", "LJU"],
    "balkan": ["SOF", "VAR", "BEG", "SKP", "TIA", "PRN", "SJJ", "ZAG", "DBV", "SPU", "LJU"],
    "portugal": ["LIS", "OPO"],
    "netherlands": ["AMS", "EIN"],
    "holland": ["AMS", "EIN"],
    "austria": ["VIE"],
    "österreich": ["VIE"],
    "switzerland": ["ZRH", "GVA", "BSL"],
    "schweiz": ["ZRH", "GVA", "BSL"],
    "poland": ["WAW", "WMI", "KRK", "GDN", "WRO", "POZ", "KTW"],
    "polen": ["WAW", "WMI", "KRK", "GDN", "WRO", "POZ", "KTW"],
    "turkey": ["IST", "SAW", "AYT"],
    "türkei": ["IST", "SAW", "AYT"],
    "croatia": ["ZAG", "DBV", "SPU"],
    "kroatien": ["ZAG", "DBV", "SPU"],
    "hungary": ["BUD"],
    "ungarn": ["BUD"],
    "czech": ["PRG", "BRQ"],
    "tschechien": ["PRG", "BRQ"],
}

# Month mappings
MONTH_NAMES = {
    "january": 1, "januar": 1, "jan": 1,
    "february": 2, "februar": 2, "feb": 2,
    "march": 3, "märz": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5, "mai": 5,
    "june": 6, "juni": 6, "jun": 6,
    "july": 7, "juli": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oktober": 10, "oct": 10, "okt": 10,
    "november": 11, "nov": 11,
    "december": 12, "dezember": 12, "dec": 12, "dez": 12,
}

# ALL destinations
DESTINATIONS = {
    # BALKANS
    "SOF": ("Sofia", "🇧🇬"), "VAR": ("Varna", "🇧🇬"), "BEG": ("Belgrade", "🇷🇸"),
    "SKP": ("Skopje", "🇲🇰"), "TIA": ("Tirana", "🇦🇱"), "PRN": ("Pristina", "🇽🇰"),
    "SJJ": ("Sarajevo", "🇧🇦"), "ZAG": ("Zagreb", "🇭🇷"), "DBV": ("Dubrovnik", "🇭🇷"),
    "SPU": ("Split", "🇭🇷"), "LJU": ("Ljubljana", "🇸🇮"),
    # GREECE
    "ATH": ("Athens", "🇬🇷"), "SKG": ("Thessaloniki", "🇬🇷"), "HER": ("Heraklion", "🇬🇷"),
    "RHO": ("Rhodes", "🇬🇷"), "CFU": ("Corfu", "🇬🇷"), "CHQ": ("Chania", "🇬🇷"),
    "JMK": ("Mykonos", "🇬🇷"), "JTR": ("Santorini", "🇬🇷"), "ZTH": ("Zakynthos", "🇬🇷"),
    # CENTRAL EUROPE
    "BUD": ("Budapest", "🇭🇺"), "VIE": ("Vienna", "🇦🇹"), "PRG": ("Prague", "🇨🇿"),
    "BRQ": ("Brno", "🇨🇿"), "WAW": ("Warsaw", "🇵🇱"), "WMI": ("Warsaw Modlin", "🇵🇱"),
    "KRK": ("Krakow", "🇵🇱"), "GDN": ("Gdansk", "🇵🇱"), "WRO": ("Wroclaw", "🇵🇱"),
    "POZ": ("Poznan", "🇵🇱"), "KTW": ("Katowice", "🇵🇱"), "BTS": ("Bratislava", "🇸🇰"),
    # GERMANY
    "BER": ("Berlin", "🇩🇪"), "FRA": ("Frankfurt", "🇩🇪"), "MUC": ("Munich", "🇩🇪"),
    "DUS": ("Dusseldorf", "🇩🇪"), "CGN": ("Cologne", "🇩🇪"), "STR": ("Stuttgart", "🇩🇪"),
    "HAM": ("Hamburg", "🇩🇪"), "DTM": ("Dortmund", "🇩🇪"), "FMM": ("Memmingen", "🇩🇪"),
    "NUE": ("Nuremberg", "🇩🇪"), "HHN": ("Frankfurt Hahn", "🇩🇪"), "FDH": ("Friedrichshafen", "🇩🇪"),
    # ITALY
    "FCO": ("Rome", "🇮🇹"), "MXP": ("Milan Malpensa", "🇮🇹"), "BGY": ("Milan Bergamo", "🇮🇹"),
    "VCE": ("Venice", "🇮🇹"), "TSF": ("Venice Treviso", "🇮🇹"), "BLQ": ("Bologna", "🇮🇹"),
    "NAP": ("Naples", "🇮🇹"), "PSA": ("Pisa", "🇮🇹"), "FLR": ("Florence", "🇮🇹"),
    "TRN": ("Turin", "🇮🇹"), "GOA": ("Genoa", "🇮🇹"), "BRI": ("Bari", "🇮🇹"),
    "BDS": ("Brindisi", "🇮🇹"), "CTA": ("Catania", "🇮🇹"), "PMO": ("Palermo", "🇮🇹"),
    "AHO": ("Alghero", "🇮🇹"), "SUF": ("Lamezia Terme", "🇮🇹"), "PSR": ("Pescara", "🇮🇹"),
    # SPAIN
    "BCN": ("Barcelona", "🇪🇸"), "MAD": ("Madrid", "🇪🇸"), "AGP": ("Malaga", "🇪🇸"),
    "VLC": ("Valencia", "🇪🇸"), "SVQ": ("Seville", "🇪🇸"), "ALC": ("Alicante", "🇪🇸"),
    "PMI": ("Palma Mallorca", "🇪🇸"), "TFS": ("Tenerife", "🇪🇸"), "LPA": ("Gran Canaria", "🇪🇸"),
    "IBZ": ("Ibiza", "🇪🇸"),
    # UK
    "LTN": ("London Luton", "🇬🇧"), "STN": ("London Stansted", "🇬🇧"),
    "LGW": ("London Gatwick", "🇬🇧"), "LHR": ("London Heathrow", "🇬🇧"),
    "MAN": ("Manchester", "🇬🇧"), "BHX": ("Birmingham", "🇬🇧"), "BRS": ("Bristol", "🇬🇧"),
    "EDI": ("Edinburgh", "🇬🇧"), "GLA": ("Glasgow", "🇬🇧"), "LPL": ("Liverpool", "🇬🇧"),
    "DUB": ("Dublin", "🇮🇪"),
    # FRANCE
    "CDG": ("Paris CDG", "🇫🇷"), "ORY": ("Paris Orly", "🇫🇷"), "BVA": ("Paris Beauvais", "🇫🇷"),
    "LYS": ("Lyon", "🇫🇷"), "MRS": ("Marseille", "🇫🇷"), "NCE": ("Nice", "🇫🇷"), "BOD": ("Bordeaux", "🇫🇷"),
    # BENELUX
    "AMS": ("Amsterdam", "🇳🇱"), "EIN": ("Eindhoven", "🇳🇱"),
    "BRU": ("Brussels", "🇧🇪"), "CRL": ("Brussels Charleroi", "🇧🇪"),
    # SCANDINAVIA
    "CPH": ("Copenhagen", "🇩🇰"), "ARN": ("Stockholm", "🇸🇪"), "MMX": ("Malmo", "🇸🇪"),
    "OSL": ("Oslo", "🇳🇴"), "HEL": ("Helsinki", "🇫🇮"),
    # SWITZERLAND
    "ZRH": ("Zurich", "🇨🇭"), "GVA": ("Geneva", "🇨🇭"), "BSL": ("Basel", "🇨🇭"),
    # MIDDLE EAST
    "TLV": ("Tel Aviv", "🇮🇱"), "LCA": ("Larnaca", "🇨🇾"), "PFO": ("Paphos", "🇨🇾"),
    "IST": ("Istanbul", "🇹🇷"), "SAW": ("Istanbul Sabiha", "🇹🇷"), "AYT": ("Antalya", "🇹🇷"),
    "DXB": ("Dubai", "🇦🇪"), "AUH": ("Abu Dhabi", "🇦🇪"),
    # PORTUGAL
    "LIS": ("Lisbon", "🇵🇹"), "OPO": ("Porto", "🇵🇹"),
    # MOLDOVA
    "KIV": ("Chisinau", "🇲🇩"),
}


def get_weekends_for_month(month: int, year: int = None) -> List[Dict]:
    """Get all weekends (Fri-Sun) in a specific month"""
    if year is None:
        year = datetime.now().year
        if month < datetime.now().month:
            year += 1
    
    weekends = []
    date = datetime(year, month, 1)
    
    while date.month == month:
        if date.weekday() == 4:  # Friday
            friday = date
            sunday = friday + timedelta(days=2)
            if sunday.month == month or friday.month == month:
                weekends.append({
                    "outbound": friday.strftime("%Y-%m-%d"),
                    "inbound": sunday.strftime("%Y-%m-%d"),
                    "display": f"{friday.strftime('%d %b')} - {sunday.strftime('%d %b')}"
                })
        date += timedelta(days=1)
    
    return weekends


def get_next_weekends(num_weeks: int = 8) -> List[Dict]:
    """Get next N weekends"""
    weekends = []
    today = datetime.now()
    
    days_until_friday = (4 - today.weekday()) % 7
    if days_until_friday == 0 and today.hour >= 12:
        days_until_friday = 7
    
    next_friday = today + timedelta(days=days_until_friday)
    
    for i in range(num_weeks):
        friday = next_friday + timedelta(weeks=i)
        sunday = friday + timedelta(days=2)
        weekends.append({
            "outbound": friday.strftime("%Y-%m-%d"),
            "inbound": sunday.strftime("%Y-%m-%d"),
            "display": f"{friday.strftime('%d %b')} - {sunday.strftime('%d %b')}"
        })
    
    return weekends


def search_flight(origin: str, dest: str, date_out: str, date_back: str) -> Optional[Dict]:
    """Search flight using fast-flights"""
    try:
        from fast_flights import FlightData, Passengers, get_flights
        
        result = get_flights(
            flight_data=[
                FlightData(date=date_out, from_airport=origin, to_airport=dest),
                FlightData(date=date_back, from_airport=dest, to_airport=origin),
            ],
            trip="round-trip",
            seat="economy",
            passengers=Passengers(adults=1),
        )
        
        if result.flights:
            cheapest = min(result.flights, key=lambda f: int(''.join(filter(str.isdigit, f.price)) or '99999'))
            price_str = ''.join(filter(str.isdigit, cheapest.price))
            return {"price": int(price_str), "airline": cheapest.name}
    except Exception as e:
        print(f"Error {dest}: {e}")
    return None


def generate_urls(dest_code: str, city: str, date_out: str, date_back: str) -> tuple:
    """Generate Google Flights and Booking URLs"""
    flight_url = f"https://www.google.com/travel/flights?q=flights+from+OTP+to+{dest_code}+on+{date_out}+returning+{date_back}&curr=EUR"
    hotel_url = f"https://www.booking.com/searchresults.html?ss={city.replace(' ', '+')}&checkin={date_out}&checkout={date_back}&group_adults=1"
    return flight_url, hotel_url


def send_telegram(text: str, chat_id: str = None):
    """Send Telegram message"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id or TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Telegram error: {e}")


def parse_command(text: str) -> Dict:
    """Parse /pull command and extract filters"""
    text = text.lower().strip()
    
    # Remove /pull prefix
    text = re.sub(r'^/pull\s*', '', text)
    
    result = {
        "month": None,
        "country": None,
        "destinations": None
    }
    
    if not text or text == "all":
        return result
    
    words = text.split()
    
    for word in words:
        # Check if it's a month
        if word in MONTH_NAMES:
            result["month"] = MONTH_NAMES[word]
        # Check if it's a country
        elif word in COUNTRY_CODES:
            result["country"] = word
            result["destinations"] = COUNTRY_CODES[word]
    
    return result


def do_search(filters: Dict, chat_id: str):
    """Execute search with filters and send results"""
    send_telegram("🔍 Suche läuft... bitte warten (~2-5 Min)", chat_id)
    
    # Determine destinations
    if filters["destinations"]:
        dest_codes = filters["destinations"]
        dest_filter = {k: v for k, v in DESTINATIONS.items() if k in dest_codes}
    else:
        dest_filter = DESTINATIONS
    
    # Determine weekends
    if filters["month"]:
        weekends = get_weekends_for_month(filters["month"])
        if not weekends:
            send_telegram(f"❌ Keine Wochenenden im gewählten Monat gefunden.", chat_id)
            return
    else:
        weekends = get_next_weekends(8)
    
    deals = []
    total = len(dest_filter) * len(weekends)
    count = 0
    
    for dest_code, (city, flag) in dest_filter.items():
        for weekend in weekends:
            count += 1
            result = search_flight(ORIGIN, dest_code, weekend["outbound"], weekend["inbound"])
            
            if result and result["price"] < 200:
                flight_url, hotel_url = generate_urls(dest_code, city, weekend["outbound"], weekend["inbound"])
                deals.append({
                    "dest": dest_code,
                    "city": city,
                    "flag": flag,
                    "weekend": weekend["display"],
                    "price": result["price"],
                    "flight_url": flight_url,
                    "hotel_url": hotel_url
                })
            
            time.sleep(0.3)
    
    # Sort by price and take top 10
    deals.sort(key=lambda x: x["price"])
    top_deals = deals[:MAX_RESULTS]
    
    # Build message
    if not top_deals:
        send_telegram("😢 Keine Deals gefunden.", chat_id)
        return
    
    filter_desc = []
    if filters["month"]:
        month_name = [k for k, v in MONTH_NAMES.items() if v == filters["month"]][0].capitalize()
        filter_desc.append(month_name)
    if filters["country"]:
        filter_desc.append(filters["country"].capitalize())
    
    title = f"🔥 Top {len(top_deals)} Deals"
    if filter_desc:
        title += f" ({', '.join(filter_desc)})"
    
    msg = [f"<b>{title}</b>\n"]
    
    for i, deal in enumerate(top_deals, 1):
        msg.append(
            f"{i}. {deal['flag']} <b>{deal['city']}</b> ({deal['weekend']})\n"
            f"   💰 €{deal['price']}\n"
            f"   <a href=\"{deal['flight_url']}\">🛫 Flug</a> | <a href=\"{deal['hotel_url']}\">🏨 Hotel</a>\n"
        )
    
    msg.append(f"\n<i>Gescannt: {len(dest_filter)} Ziele × {len(weekends)} Wochenenden</i>")
    
    send_telegram("\n".join(msg), chat_id)


def handle_update(update: Dict):
    """Handle incoming Telegram update"""
    if "message" not in update:
        return
    
    message = update["message"]
    chat_id = str(message["chat"]["id"])
    text = message.get("text", "")
    
    if text.startswith("/pull"):
        filters = parse_command(text)
        # Run search in background thread
        thread = threading.Thread(target=do_search, args=(filters, chat_id))
        thread.start()
    
    elif text.startswith("/help"):
        help_text = """<b>🛫 Weekend Deal Bot</b>

<b>Commands:</b>
/pull - Top 10 billigste Flüge
/pull december - Nur Dezember
/pull germany - Nur Deutschland
/pull december germany - Kombiniert

<b>Verfügbare Länder:</b>
germany, italy, spain, greece, uk, france, balkans, portugal, netherlands, austria, switzerland, poland, turkey, croatia, hungary, czech

<b>Monate:</b>
january, february, march, april, may, june, july, august, september, october, november, december

<i>Automatischer Scan täglich um 22:00 Uhr</i>"""
        send_telegram(help_text, chat_id)
    
    elif text.startswith("/start"):
        send_telegram("👋 Willkommen! Nutze /pull für Deals oder /help für Hilfe.", chat_id)


def scheduled_scan():
    """Daily scheduled scan at 22:00"""
    print(f"[{datetime.now()}] Running scheduled scan...")
    filters = {"month": None, "country": None, "destinations": None}
    do_search(filters, TELEGRAM_CHAT_ID)


def run_bot():
    """Main bot loop using long polling"""
    print("🤖 Bot started!")
    
    # Schedule daily scan at 22:00
    schedule.every().day.at("22:00").do(scheduled_scan)
    
    last_update_id = 0
    
    while True:
        try:
            # Check for scheduled tasks
            schedule.run_pending()
            
            # Poll for new messages
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
            params = {"offset": last_update_id + 1, "timeout": 30}
            
            response = requests.get(url, params=params, timeout=35)
            data = response.json()
            
            if data.get("ok") and data.get("result"):
                for update in data["result"]:
                    last_update_id = update["update_id"]
                    handle_update(update)
        
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    run_bot()
