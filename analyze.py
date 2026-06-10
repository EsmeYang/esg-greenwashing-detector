"""
ESG Greenwashing Detector
Analyzes ESG reports to compare buzzword density vs. quantitative data density.
A high ratio (buzzwords per data point) signals reports that warrant closer scrutiny.

Author: Esme Yang
Created for LCOY China 2026
"""

import pdfplumber
import os
import re

# Climate-related buzzwords (Chinese and English)
BUZZ_CN = ["绿色","低碳","可持续","碳中和","碳达峰","减排","环保","生态","清洁","绿色发展","气候"]
BUZZ_EN = ["green","sustainable","carbon neutral","low carbon","emission","eco","clean energy","climate","ESG"]

# Pattern to detect quantified data points with units
NUMBER_PATTERN = re.compile(r'\d+\.?\d*\s*(?:万吨|吨|tCO2|kwh|度|%|亿|万|MW|GW|kg|吨标准煤|tce)')

def analyze_report(filepath, company_name=None):
    """
    Analyze a single ESG report PDF.
    Returns a dict with buzzword density, data point density, and ratio.
    """
    full_text = ""
    with pdfplumber.open(filepath) as pdf:
        total_pages = len(pdf.pages)
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                full_text += t + "\n"

    if not full_text.strip():
        return None

    total_words = len(full_text.split())
    text_lower = full_text.lower()

    buzz_count = sum(text_lower.count(w.lower()) for w in BUZZ_CN + BUZZ_EN)
    data_points = len(NUMBER_PATTERN.findall(full_text))

    buzz_density = buzz_count / (total_words / 1000) if total_words > 0 else 0
    data_density = data_points / (total_words / 1000) if total_words > 0 else 0
    ratio = buzz_density / data_density if data_density > 0 else 999

    return {
        "file": os.path.basename(filepath),
        "company": company_name or os.path.basename(filepath),
        "pages": total_pages,
        "words": total_words,
        "buzzwords": buzz_count,
        "data_points": data_points,
        "buzz_density": round(buzz_density, 1),
        "data_density": round(data_density, 1),
        "ratio": round(ratio, 1)
    }

def analyze_folder(folder_path):
    """
    Analyze all PDF files in a folder.
    Prints results sorted by ratio (highest = most greenwashing risk).
    """
    results = []

    for f in sorted(os.listdir(folder_path)):
        if not f.upper().endswith(".PDF"):
            continue
        filepath = os.path.join(folder_path, f)
        print(f"Analyzing {f}...")
        try:
            result = analyze_report(filepath)
            if result:
                results.append(result)
                print(f"  Ratio: {result['ratio']}  "
                      f"Buzzwords: {result['buzzwords']}  "
                      f"Data points: {result['data_points']}")
        except Exception as e:
            print(f"  ERROR: {e}")

    results.sort(key=lambda x: x["ratio"], reverse=True)

    print("\n" + "=" * 60)
    print("RANKING: Most talk, least proof (higher ratio = more risk)")
    print("=" * 60)
    for i, r in enumerate(results, 1):
        print(f"{i:2}. {r['company']:<30} ratio={r['ratio']:<6} "
              f"buzz={r['buzzwords']:<5} data={r['data_points']}")

    return results

if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "./reports"
    analyze_folder(folder)
