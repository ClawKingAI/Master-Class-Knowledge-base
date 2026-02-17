#!/usr/bin/env python3
"""Georgia Surplus-Donation Lead Scraper for Thrift Store Outreach"""
import json
import csv
import re
import urllib.request
import urllib.error
from datetime import datetime
from urllib.parse import quote_plus

# Load Tavily config
with open('/data/.openclaw/workspace/tavily_config.json') as f:
    config = json.load(f)

API_KEY = config['api_key']
TAVILY_API = "https://api.tavily.com"

SEARCH_QUERIES = [
    "Georgia business liquidation surplus inventory",
    "Georgia warehouse overstock clearance sale",
    "Georgia estate liquidation company",
    "Georgia business closing sale surplus",
    "Atlanta surplus inventory liquidation",
    "Georgia thrift store donation contacts",
    "Georgia commercial surplus goods",
    "Georgia inventory liquidation companies"
]

def tavily_search(query, search_depth="advanced", max_results=20):
    """Search using Tavily API"""
    url = f"{TAVILY_API}/search"
    data = json.dumps({
        "api_key": API_KEY,
        "query": query,
        "search_depth": search_depth,
        "max_results": max_results,
        "include_answer": True,
        "include_raw_content": True
    }).encode()
    
    req = urllib.request.Request(
        url, data=data, 
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    try:
        response = urllib.request.urlopen(req)
        return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        print(f"Error: {e.code} - {e.reason}")
        return None

def extract_contact_info(text, url):
    """Extract contact information from text"""
    if not text:
        return {}
    
    # Patterns
    email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
    phone_pattern = r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}'
    
    emails = re.findall(email_pattern, text)
    phones = re.findall(phone_pattern, text)
    
    # Extract business name from URL or text
    business_name = ""
    if url:
        # Try to extract from domain
        domain = url.replace('https://', '').replace('http://', '').split('/')[0]
        business_name = domain.replace('www.', '').split('.')[0].title()
    
    return {
        "emails": list(set(emails)),
        "phones": list(set(phones)),
        "business_name": business_name
    }

def format_address(text):
    """Try to format address from text"""
    # Georgia address pattern
    address_pattern = r'\d+[^,]*(?:,\s*[^,]+)*\s*,?\s*(?:Georgia|GA)\s*\d{5}(?:-\d{4})?'
    matches = re.findall(address_pattern, text, re.IGNORECASE)
    return matches[0] if matches else ""

def scrape_all():
    """Main scraping function"""
    all_results = []
    all_urls = set()  # For deduplication
    
    print(f"Starting Georgia Surplus Lead Scraper")
    print(f"Queries: {len(SEARCH_QUERIES)}")
    print(f"Time: {datetime.now()}\n")
    
    for i, query in enumerate(SEARCH_QUERIES, 1):
        print(f"[{i}/{len(SEARCH_QUERIES)}] Searching: {query}")
        
        results = tavily_search(query)
        if not results or 'results' not in results:
            print(f"  ❌ No results")
            continue
        
        for result in results.get('results', []):
            url = result.get('url', '')
            
            # Deduplicate
            if url in all_urls:
                continue
            all_urls.add(url)
            
            title = result.get('title', '')
            text = result.get('raw_content', result.get('content', ''))
            
            # Extract info
            contact = extract_contact_info(text, url)
            address = format_address(text)
            
            lead = {
                "business_name": title.split('|')[0].strip() if '|' in title else title,
                "contact_name": "",
                "phone": contact['phones'][0] if contact['phones'] else "",
                "email": contact['emails'][0] if contact['emails'] else "",
                "website": url,
                "address": address,
                "surplus_type": query.replace("Georgia ", "").title(),
                "notes": text[:500] + "..." if len(text) > 500 else text,
                "source_url": url,
                "scraped_at": datetime.now().isoformat()
            }
            
            all_results.append(lead)
            print(f"  ✓ {title[:60]}...")
        
        print(f"  Found {len(results.get('results', []))} new leads\n")
    
    return all_results

def save_results(leads):
    """Save to JSON and CSV"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # JSON
    json_file = f"/data/.openclaw/workspace/surplus_leads_{timestamp}.json"
    with open(json_file, 'w') as f:
        json.dump(leads, f, indent=2)
    
    # CSV
    csv_file = f"/data/.openclaw/workspace/surplus_leads_{timestamp}.csv"
    fieldnames = ["business_name", "contact_name", "phone", "email", "website", 
                  "address", "surplus_type", "notes", "source_url", "scraped_at"]
    
    with open(csv_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(leads)
    
    return json_file, csv_file

if __name__ == '__main__':
    print("=" * 60)
    print("GEORGIA SURPLUS LEAD SCRAPER")
    print("=" * 60)
    
    # Run scrape
    leads = scrape_all()
    
    if leads:
        json_file, csv_file = save_results(leads)
        print(f"\n✅ SCRAPE COMPLETE")
        print(f"Total leads: {len(leads)}")
        print(f"JSON: {json_file}")
        print(f"CSV: {csv_file}")
    else:
        print("\n❌ No leads found")
