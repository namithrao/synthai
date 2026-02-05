import os
import requests
from typing import Optional
from pathlib import Path

class ContentDownloader:
    """
    Downloads full-text content (XML/PDF) for papers.
    Prioritizes XML from PMC.
    """
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    
    def __init__(self, storage_dir: str = "synthai/data/raw_papers/", email: str = "conductor@hypoai.dev"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.email = email

    def download_xml(self, pmcid: str) -> Optional[str]:
        """
        Downloads full-text JATS XML for a given PMCID using EFetch.
        """
        # Ensure PMCID has the 'PMC' prefix if it doesn't already
        clean_id = pmcid if pmcid.startswith("PMC") else f"PMC{pmcid}"
        # But for EFetch, we often just need the numeric part or the full ID
        # EFetch db=pmc works with the numeric ID or PMC prefix
        
        fetch_params = {
            "db": "pmc",
            "id": clean_id,
            "retmode": "xml",
            "email": self.email
        }
        
        try:
            resp = requests.get(f"{self.BASE_URL}/efetch.fcgi", params=fetch_params)
            resp.raise_for_status()
            
            # Save to disk
            file_path = self.storage_dir / f"{clean_id}.xml"
            with open(file_path, "wb") as f:
                f.write(resp.content)
            
            return str(file_path)
            
        except Exception as e:
            print(f"Error downloading XML for {clean_id}: {e}")
            return None

    def download_pdf(self, pdf_url: str, filename: str) -> Optional[str]:
        """
        Fallback to download PDF if XML is unavailable.
        """
        try:
            resp = requests.get(pdf_url, stream=True)
            resp.raise_for_status()
            
            file_path = self.storage_dir / f"{filename}.pdf"
            with open(file_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return str(file_path)
        except Exception as e:
            print(f"Error downloading PDF from {pdf_url}: {e}")
            return None
