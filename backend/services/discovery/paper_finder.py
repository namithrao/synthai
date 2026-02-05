import requests
from typing import List, Optional
from bs4 import BeautifulSoup
from synthai.backend.schemas import PaperMetadata, SearchQuery, PICO

class PaperFinder:
    """
    Service to find papers via NCBI E-utilities (PubMed/PMC).
    Optimized for high recall using PICO parameters.
    """
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    
    def __init__(self, email: str = "conductor@hypoai.dev"):
        self.email = email

    def generate_query(self, hypothesis: str) -> SearchQuery:
        """
        Fallback keyword extraction from raw hypothesis.
        """
        core_entities = []
        if "distal femur" in hypothesis.lower():
            core_entities.append("distal femur fracture")
        if "weight bearing" in hypothesis.lower():
            core_entities.append("weight bearing")
        if "plate" in hypothesis.lower():
            core_entities.append("plating")
            
        boolean_query = " AND ".join(core_entities)
        
        return SearchQuery(
            original_hypothesis=hypothesis,
            generated_query=boolean_query,
            keywords=core_entities
        )

    def generate_query_from_pico(self, pico: PICO) -> SearchQuery:
        """
        Generates a broad, high-recall boolean query using PICO components.
        Solves the 'root issue' by relying on PubMed's Automatic Term Mapping (ATM)
        instead of restrictive [Text Word] tags or manual word splitting.
        """
        def _clean(text: str) -> str:
            if not text: return ""
            # Remove high-frequency fillers that can pollute search logic
            fillers = {"patients", "with", "treatment", "therapy", "management", "approach"}
            return " ".join([w for w in text.split() if w.lower() not in fillers])

        p = _clean(pico.population)
        i = _clean(pico.intervention)
        c = _clean(pico.comparison)
        o = _clean(pico.outcome)

        # CORE STRATEGY: (Population) AND (Intervention OR Comparison OR Outcome)
        # We use unquoted terms to let PubMed map to MeSH terms and synonyms.
        # We only use quotes if the term has special characters or we want an exact phrase.
        
        parts = []
        if p:
            parts.append(f"({p})")
        
        # Join other PICO elements with OR to ensure we capture any paper 
        # discussing the population in the context of the I, C, or O.
        others = [x for x in [i, c, o] if x]
        if others:
            parts.append(f"({' OR '.join(others)})")
            
        # Result: "(distal femur fractures) AND (dual plating OR lateral plating OR healing time)"
        boolean_query = " AND ".join(parts) if parts else "all[filter]"
            
        return SearchQuery(
            original_hypothesis=f"P: {pico.population}, I: {pico.intervention}, C: {pico.comparison}, O: {pico.outcome}",
            generated_query=boolean_query,
            keywords=[p, i, c, o]
        )

    def search(self, query: SearchQuery, limit: int = 10) -> List[PaperMetadata]:
        """
        Searches PMC for papers matching the query.
        Broadened to all PMC full-text papers.
        """
        # 1. ESearch: Get PMC IDs
        full_query_str = query.generated_query
        
        search_params = {
            "db": "pmc",
            "term": full_query_str,
            "retmax": limit,
            "usehistory": "y",
            "email": self.email,
            "retmode": "json",
            "sort": "relevance"
        }
        
        try:
            resp = requests.get(f"{self.BASE_URL}/esearch.fcgi", params=search_params)
            resp.raise_for_status()
            data = resp.json()
            
            # Extract IDs
            id_list = data.get("esearchresult", {}).get("idlist", [])
            if not id_list:
                return []
                
            return self._fetch_details(id_list)
            
        except Exception as e:
            print(f"Error during search: {e}")
            return []

    def _fetch_details(self, pmc_ids: List[str]) -> List[PaperMetadata]:
        """
        EFetch: Get metadata for the list of PMC IDs.
        """
        ids_str = ",".join(pmc_ids)
        fetch_params = {
            "db": "pmc",
            "id": ids_str,
            "retmode": "xml",
            "email": self.email
        }
        
        results = []
        try:
            resp = requests.get(f"{self.BASE_URL}/efetch.fcgi", params=fetch_params)
            resp.raise_for_status()
            
            soup = BeautifulSoup(resp.content, "xml")
            
            for article in soup.find_all("article"):
                try:
                    meta = self._parse_article_soup(article)
                    if meta:
                        results.append(meta)
                except Exception as parse_e:
                    print(f"Error parsing article: {parse_e}")
                    
        except Exception as e:
            print(f"Error during fetch: {e}")
            
        return results

    def _parse_article_soup(self, article: BeautifulSoup) -> Optional[PaperMetadata]:
        """
        Extracts metadata from a JATS XML article soup element.
        """
        front = article.find("front")
        if not front:
            return None
            
        article_meta = front.find("article-meta")
        if not article_meta:
            return None
            
        # Title
        title_node = article_meta.find("article-title")
        article_title = title_node.get_text(separator=" ").strip() if title_node else "Unknown Title"
        
        # PMC ID
        pmcid = None
        for aid in article_meta.find_all("article-id"):
            id_type = aid.get("pub-id-type")
            if id_type in ["pmcid", "pmc"]:
                pmcid = aid.text.strip()
                if pmcid and not pmcid.startswith("PMC"):
                    pmcid = f"PMC{pmcid}"
        
        # Authors
        authors = []
        for contrib in article_meta.find_all("contrib", {"contrib-type": "author"}):
            surname = contrib.find("surname")
            given = contrib.find("given-names")
            s = surname.text.strip() if surname else ""
            g = given.text.strip() if given else ""
            if s or g:
                authors.append(f"{s}, {g}")

        # Abstract
        abstract_node = article_meta.find("abstract")
        abstract_text = abstract_node.get_text(separator=" ").strip() if abstract_node else ""
            
        # Journal
        journal_meta = front.find("journal-meta")
        journal_title = "Unknown Journal"
        if journal_meta:
            jt = journal_meta.find("journal-title")
            if jt:
                journal_title = jt.text.strip()
                
        # XML URL
        xml_url = f"https://www.ncbi.nlm.nih.gov/pmc/oai/oai.cgi?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:{pmcid}&metadataPrefix=pmc" if pmcid else None
        
        return PaperMetadata(
            title=article_title,
            authors=authors,
            journal=journal_title,
            publication_date="2023", 
            pmcid=pmcid,
            abstract=abstract_text,
            xml_url=xml_url,
            source="PMC"
        )