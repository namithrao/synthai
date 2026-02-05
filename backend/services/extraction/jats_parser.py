import pandas as pd
from lxml import etree
from typing import List, Optional
from synthai.backend.schemas import TableAsset
from bs4 import BeautifulSoup

class JatsParser:
    """
    Parser for PMC JATS XML files.
    Focuses on extracting tables and figures.
    """
    
    def __init__(self, xml_content: str, paper_id: str):
        self.paper_id = paper_id
        self.soup = BeautifulSoup(xml_content, "xml")
        # Also keep lxml tree for more precise path navigation if needed
        self.tree = etree.fromstring(xml_content.encode('utf-8'))

    def extract_tables(self) -> List[TableAsset]:
        """
        Extracts all <table-wrap> elements and converts internal tables to Markdown.
        """
        tables = []
        table_wraps = self.soup.find_all("table-wrap")
        
        for i, wrap in enumerate(table_wraps):
            table_id = wrap.get("id", f"table-{i+1}")
            
            # Extract Caption
            caption_node = wrap.find("caption")
            caption = ""
            if caption_node:
                caption = caption_node.get_text(separator=" ").strip()
            
            # Find the actual <table> element
            table_node = wrap.find("table")
            if not table_node:
                continue
                
            # Convert to Markdown using Pandas
            try:
                from io import StringIO
                # pandas read_html expects a string, using StringIO to avoid warning
                df_list = pd.read_html(StringIO(str(table_node)))
                if df_list:
                    df = df_list[0]
                    markdown_content = df.to_markdown(index=False)
                    print(f"    [JatsParser] Extracted table {table_id}. Content length: {len(markdown_content)}")
                    # print(f"--- TABLE DEBUG ---\n{markdown_content}\n-------------------")
                    
                    tables.append(TableAsset(
                        table_id=table_id,
                        caption=caption,
                        text_content=markdown_content,
                        paper_id=self.paper_id
                    ))
            except Exception as e:
                print(f"Error parsing table {table_id} in {self.paper_id}: {e}")
                
        return tables

    def extract_figures(self) -> List[dict]:
        """
        Extracts all <fig> elements with their captions and graphic links.
        """
        figures = []
        fig_nodes = self.soup.find_all("fig")
        
        for i, fig in enumerate(fig_nodes):
            fig_id = fig.get("id", f"fig-{i+1}")
            
            # Extract Caption
            caption_node = fig.find("caption")
            caption = ""
            if caption_node:
                caption = caption_node.get_text(separator=" ").strip()
                
            # Extract Graphic Link (usually relative path or PMC specific)
            graphic = fig.find("graphic")
            graphic_link = ""
            if graphic:
                graphic_link = graphic.get("xlink:href") or graphic.get("href", "")
                
            figures.append({
                "fig_id": fig_id,
                "caption": caption,
                "graphic_link": graphic_link,
                "paper_id": self.paper_id
            })
            
        return figures
