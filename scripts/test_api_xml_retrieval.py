import os
import sys
from pathlib import Path

# Ensure backend is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from synthai.backend.services.discovery.paper_finder import PaperFinder
from synthai.backend.services.discovery.content_downloader import ContentDownloader

def test_retrieval():
    hypothesis = "In patients with distal femur fractures, does a dual plate approach or a lateral plate approach lead to faster time to weight bearing?"
    
    print(f"1. Generating query for hypothesis: {hypothesis}")
    finder = PaperFinder()
    query = finder.generate_query(hypothesis)
    print(f"   Generated Query: {query.generated_query}")
    
    print("\n2. Searching PMC for Open Access papers...")
    results = finder.search(query, limit=1)
    
    if not results:
        print("   No papers found. Check API or query filters.")
        return
        
    paper = results[0]
    print(f"   Found Paper: {paper.title} (PMCID: {paper.pmcid})")
    
    print(f"\n3. Downloading full-text XML for {paper.pmcid}...")
    downloader = ContentDownloader()
    xml_path = downloader.download_xml(paper.pmcid)
    
    if xml_path and os.path.exists(xml_path):
        print(f"   Successfully downloaded to: {xml_path}")
        
        print("\n4. Inspecting XML Structure (Sample):")
        with open(xml_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Look for tables and figures
        import re
        tables = re.findall(r'<table-wrap', content)
        figs = re.findall(r'<fig', content)
        
        print(f"   - Total <table-wrap> tags found: {len(tables)}")
        print(f"   - Total <fig> tags found: {len(figs)}")
        
        if len(tables) > 0:
            print("\n--- First Table-Wrap Snippet ---")
            start = content.find("<table-wrap")
            # Print first 1000 chars of the table wrap
            print(content[start:start+1000] + "...")
            
    else:
        print("   Download failed.")

if __name__ == "__main__":
    test_retrieval()