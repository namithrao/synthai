from typing import List, Tuple, Optional
from synthai.backend.schemas import PaperMetadata, SearchQuery, RelevanceResult, PICO
from synthai.backend.services.discovery.paper_finder import PaperFinder
from synthai.backend.services.discovery.relevance_filter import RelevanceFilter
from synthai.backend.services.discovery.content_downloader import ContentDownloader
from synthai.backend.services.discovery.pico_decomposer import PICODecomposer

class DiscoveryService:
    """
    Orchestrates the discovery pipeline: 
    Hypothesis -> PICO -> Query -> Search -> Filter -> Download
    """
    
    def __init__(self, storage_dir: str = "synthai/data/raw_papers/"):
        self.finder = PaperFinder()
        self.filter = RelevanceFilter()
        self.downloader = ContentDownloader(storage_dir=storage_dir)
        self.decomposer = PICODecomposer()

    def run_discovery(self, hypothesis: str, limit: int = 10, pico: Optional[PICO] = None) -> List[Tuple[PaperMetadata, RelevanceResult, str]]:
        """
        Runs the full discovery flow.
        """
        # 1. Decompose into PICO if not provided
        if not pico:
            pico = self.decomposer.decompose(hypothesis)
        
        # 2. Generate Query
        query = self.finder.generate_query_from_pico(pico)
        
        # 3. Search
        papers = self.finder.search(query, limit=limit)
        
        results = []
        for paper in papers:
            # 4. Filter
            relevance = self.filter.evaluate(hypothesis, paper)
            
            local_path = None
            if relevance.is_relevant:
                # 5. Download
                if paper.pmcid:
                    local_path = self.downloader.download_xml(paper.pmcid)
            
            results.append((paper, relevance, local_path or ""))
            
        return results
