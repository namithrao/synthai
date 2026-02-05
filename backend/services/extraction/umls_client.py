import os
import requests
import re
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

load_dotenv()

class UmlsClient:
    """
    Authoritative resolution of UMLS CUIs to Preferred Labels and Semantic Types.
    """
    
    BASE_URL = "https://uts-ws.nlm.nih.gov/rest"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("UMLS_API_KEY")
        if not self.api_key:
            print("Warning: UMLS_API_KEY not found. UmlsClient will be in degraded mode.")

    def get_preferred_label(self, cui: str) -> Optional[str]:
        """
        Retrieves a human-friendly preferred label for a CUI.
        """
        if not self.api_key:
            return None
            
        params = {"apiKey": self.api_key}
        
        try:
            resp = requests.get(f"{self.BASE_URL}/content/current/CUI/{cui}", params=params)
            resp.raise_for_status()
            data = resp.json().get("result", {})
            
            # The 'name' is often technical. Let's try to find a simpler one if possible.
            # But for now, we'll take the result name and clean it.
            name = data.get("name", "")
            
            # Clean common technical suffixes (e.g., ":Find:Pt:^Patient:Nom")
            if ":" in name and len(name) > 20:
                name = name.split(":")[0]
                
            return name
        except Exception as e:
            print(f"UMLS API Error for {cui}: {e}")
            return None

    def get_semantic_types(self, cui: str) -> List[str]:
        """
        Retrieves the TUI codes (e.g., T047) for a CUI.
        """
        if not self.api_key:
            return []
            
        params = {
            "apiKey": self.api_key
        }
        
        try:
            resp = requests.get(f"{self.BASE_URL}/content/current/CUI/{cui}", params=params)
            resp.raise_for_status()
            data = resp.json()
            
            # Semantic types are in 'result' -> 'semanticTypes'
            types = data.get("result", {}).get("semanticTypes", [])
            
            tuis = []
            for t in types:
                uri = t.get("uri", "")
                # TUI is usually at the end of the URI: .../T047
                tui = uri.split("/")[-1]
                if tui.startswith("T"):
                    tuis.append(tui)
                else:
                    # Fallback to name if TUI code not easily parsed from URI
                    tuis.append(t.get("name"))
            return tuis
        except Exception as e:
            print(f"UMLS API Error for {cui}: {e}")
            return []

    def get_details(self, cui: str) -> Dict[str, Any]:
        """
        Gets full details for a CUI.
        """
        if not self.api_key:
            return {}
            
        params = {
            "apiKey": self.api_key
        }
        
        try:
            resp = requests.get(f"{self.BASE_URL}/content/current/CUI/{cui}", params=params)
            resp.raise_for_status()
            return resp.json().get("result", {})
        except Exception as e:
            print(f"UMLS API Error for {cui}: {e}")
            return {}

    def search(self, text: str) -> Optional[str]:
        """
        Searches for a CUI matching the provided text with multiple fallbacks.
        """
        if not self.api_key:
            return None
            
        # Remove special characters that cause API 400 errors
        clean_text = re.sub(r'[^\w\s]', ' ', text).strip()
        
        search_types = ["exact", "normalizedString", "words", "approximate"]
        
        for s_type in search_types:
            params = {
                "apiKey": self.api_key,
                "string": clean_text if s_type != "exact" else text,
                "searchType": s_type
            }
            
            try:
                resp = requests.get(f"{self.BASE_URL}/search/current", params=params)
                # If we get a 400, just move to the next search type
                if resp.status_code == 400:
                    continue
                resp.raise_for_status()
                results = resp.json().get("result", {}).get("results", [])
                
                if results:
                    return results[0].get("ui")
            except Exception as e:
                # Silently fail and try next fallback
                continue
            
        return None
