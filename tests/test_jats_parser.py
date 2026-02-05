import pytest
from synthai.backend.services.extraction.jats_parser import JatsParser

SAMPLE_JATS = """<?xml version="1.0" encoding="UTF-8"?>
<article>
    <front>
        <article-meta>
            <title-group>
                <article-title>Test Article</article-title>
            </title-group>
        </article-meta>
    </front>
    <body>
        <p>Some text here.</p>
        <table-wrap id="T1">
            <caption><p>Table 1: Patient Demographics</p></caption>
            <table>
                <thead>
                    <tr>
                        <th>Variable</th>
                        <th>Value</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>Age</td>
                        <td>45 ± 10</td>
                    </tr>
                    <tr>
                        <td>BMI</td>
                        <td>28.5</td>
                    </tr>
                </tbody>
            </table>
        </table-wrap>
        <fig id="F1">
            <caption><p>Figure 1: Survival Curve</p></caption>
            <graphic xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="fig1.jpg"/>
        </fig>
    </body>
</article>
"""

def test_extract_tables():
    parser = JatsParser(SAMPLE_JATS, "test-paper")
    tables = parser.extract_tables()
    
    assert len(tables) == 1
    assert tables[0].table_id == "T1"
    assert "Patient Demographics" in tables[0].caption
    assert "Age" in tables[0].text_content
    assert "45 ± 10" in tables[0].text_content
    assert "BMI" in tables[0].text_content

def test_extract_figures():
    parser = JatsParser(SAMPLE_JATS, "test-paper")
    figures = parser.extract_figures()
    
    assert len(figures) == 1
    assert figures[0]["fig_id"] == "F1"
    assert "Survival Curve" in figures[0]["caption"]
    assert figures[0]["graphic_link"] == "fig1.jpg"
