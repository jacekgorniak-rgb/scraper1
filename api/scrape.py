"""
API Scraper Vercel — Récupère les prix BTC en scrapant les pages web
Extended, Nado, Variational, 01.xyz
"""

import json
import re
from http.server import BaseHTTPRequestHandler

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    pass  # Vercel installe depuis requirements.txt


# ══════════════════════════════════════════════════════════════════════════════
#  SCRAPERS
# ══════════════════════════════════════════════════════════════════════════════

def scrape_variational():
    """Variational - API REST (fonctionne)"""
    try:
        resp = requests.get(
            "https://omni-client-api.prod.ap-northeast-1.variational.io/metadata/stats",
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        for listing in data.get("listings", []):
            if listing.get("ticker") == "BTC":
                return {
                    "price": float(listing.get("mark_price", 0)),
                    "source": "variational",
                    "method": "api",
                    "success": True
                }
        
        return {"success": False, "error": "BTC not found", "source": "variational"}
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "variational"}


def scrape_extended():
    """Extended - Scraping de la page HTML"""
    try:
        # Récupérer la page
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        resp = requests.get(
            "https://app.extended.exchange/perp/BTC-USD",
            headers=headers,
            timeout=10
        )
        resp.raise_for_status()
        
        # Parser le HTML
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Chercher le prix dans le HTML
        # Stratégie 1 : Chercher dans le texte de la page
        text = soup.get_text()
        
        # Regex pour trouver un prix BTC (5 chiffres avec décimales)
        # Format attendu : $68,920.50 ou 68920.50
        pattern = r'\$?([0-9]{2},?[0-9]{3}\.?[0-9]{0,2})'
        matches = re.findall(pattern, text)
        
        if matches:
            # Prendre le premier match qui ressemble à un prix BTC
            for match in matches:
                price_str = match.replace(',', '')
                try:
                    price = float(price_str)
                    # Vérifier que c'est dans une fourchette réaliste pour BTC
                    if 50000 < price < 150000:
                        return {
                            "price": price,
                            "source": "extended",
                            "method": "scraping",
                            "success": True
                        }
                except:
                    continue
        
        # Si aucun prix trouvé
        return {
            "success": False,
            "error": "Price not found in HTML",
            "source": "extended",
            "debug": text[:500]  # Premiers 500 chars pour debug
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "extended"}


def scrape_nado():
    """Nado - Scraping de la page HTML"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        resp = requests.get(
            "https://www.nado.xyz/",
            headers=headers,
            timeout=10
        )
        resp.raise_for_status()
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        text = soup.get_text()
        
        # Chercher le prix BTC
        pattern = r'\$?([0-9]{2},?[0-9]{3}\.?[0-9]{0,2})'
        matches = re.findall(pattern, text)
        
        if matches:
            for match in matches:
                price_str = match.replace(',', '')
                try:
                    price = float(price_str)
                    if 50000 < price < 150000:
                        return {
                            "price": price,
                            "source": "nado",
                            "method": "scraping",
                            "success": True
                        }
                except:
                    continue
        
        return {
            "success": False,
            "error": "Price not found in HTML",
            "source": "nado"
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "nado"}


def scrape_zero_one():
    """01.xyz - Scraping de la page HTML"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        resp = requests.get(
            "https://01.xyz/trade?market=BTCUSD",
            headers=headers,
            timeout=10
        )
        resp.raise_for_status()
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        text = soup.get_text()
        
        pattern = r'\$?([0-9]{2},?[0-9]{3}\.?[0-9]{0,2})'
        matches = re.findall(pattern, text)
        
        if matches:
            for match in matches:
                price_str = match.replace(',', '')
                try:
                    price = float(price_str)
                    if 50000 < price < 150000:
                        return {
                            "price": price,
                            "source": "01.xyz",
                            "method": "scraping",
                            "success": True
                        }
                except:
                    continue
        
        return {
            "success": False,
            "error": "Price not found in HTML",
            "source": "01.xyz"
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "01.xyz"}


# ══════════════════════════════════════════════════════════════════════════════
#  VERCEL HANDLER
# ══════════════════════════════════════════════════════════════════════════════

class handler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        """Endpoint GET /api/scrape - Retourne les 4 prix scrapés"""
        
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "s-maxage=5, stale-while-revalidate=10")
        self.end_headers()
        
        # Scraper tous les sites
        results = {
            "variational": scrape_variational(),
            "extended": scrape_extended(),
            "nado": scrape_nado(),
            "zeroOne": scrape_zero_one(),
        }
        
        # Compter succès
        success_count = sum(1 for r in results.values() if r.get("success"))
        
        response = {
            "ok": True,
            "timestamp": self.date_time_string(),
            "success_count": success_count,
            "total": 4,
            "prices": results
        }
        
        self.wfile.write(json.dumps(response, indent=2).encode())
    
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
