#!/usr/bin/env python3
import argparse
import os
import sys
import re
import logging
from bookops_nypl_platform import PlatformSession, PlatformToken

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

def init_platform_session() -> PlatformSession | None:
    client_id = os.getenv("OAUTH_CLIENT_ID")
    client_secret = os.getenv("OAUTH_CLIENT_SECRET")
    oauth_server = os.getenv("OAUTH_SERVER")

    if not (client_id and client_secret and oauth_server):
        logging.error("Platform API credentials not fully set in environment.")
        return None

    try:
        token = PlatformToken(
            client_id=client_id,
            client_secret=client_secret,
            oauth_server=oauth_server
        )
        session = PlatformSession(authorization=token)
        logging.info("Successfully connected to NYPL Platform API.")
        return session
    except Exception as e:
        logging.error(f"Failed to authenticate with Platform API: {e}")
        return None

def clean_bnumber(bnum: str) -> str:
    clean = bnum.strip().lower()
    if clean.startswith('b'):
        clean = clean[1:]
    if len(clean) == 9:
        clean = clean[:8]
    return clean

def extract_box_number(item: dict) -> str:
    """Aggressively searches the NYPL item record to find the Box/Volume number."""
    
    # 1. Check Sierra Field Tag 'v' (This is where NYPL catalogers officially put Box numbers)
    for field in item.get('varFields', []):
        if field.get('fieldTag') == 'v':
            content = field.get('content')
            if content:
                return str(content).strip()

    # 2. Check top-level API volume field
    vol = item.get('volume', '')
    if vol:
        return str(vol).strip()

    # 3. Check if it was manually typed into the end of the Call Number (older records)
    call_num = item.get('callNumber', '')
    match = re.search(r'\b(Box|Ovz|Fol|Folder|Vol|v\.).*$', call_num, re.IGNORECASE)
    if match:
        return match.group(0).strip()
        
    return "[No Box Listed]"

def natural_sort_key(item_tuple):
    """Sorts strings with numbers properly (so Box 2 comes before Box 10)."""
    vol_str = item_tuple[1] # The extracted volume/box string
    
    # Split the string into text and integer parts for sorting
    parts = [int(text) if text.isdigit() else text.lower() 
             for text in re.split(r'(\d+)', vol_str)]
    return parts

def main():
    setup_logging()
    
    parser = argparse.ArgumentParser(
        description='Fetch a full catalog record AND neatly print its attached item barcodes.'
    )
    parser.add_argument('-i', '--bnumber', required=True, help='B-number (Bib ID) to look up')
    args = parser.parse_args()

    session = init_platform_session()
    if not session:
        sys.exit(1)
        
    raw_bnum = clean_bnumber(args.bnumber)
    
    # 1. FETCH BIB
    logging.info(f"Querying Platform API for Bib ID: b{raw_bnum}")
    try:
        response = session.get_bib(nyplSource="sierra-nypl", id=raw_bnum)
        if response.status_code == 200:
            data = response.json().get('data', {})
            title = data.get('title', 'Unknown Title')
            print("\n" + "="*70)
            print(f"BIBLIOGRAPHIC RECORD: b{raw_bnum}")
            print(f"Title: {title}")
            print("="*70)
        else:
            logging.error(f"Failed to fetch Bib record. Status: {response.status_code}")
    except Exception as e:
        logging.error(f"Bib API query failed: {e}")

    # 2. FETCH ITEMS
    logging.info(f"Fetching attached physical items for b{raw_bnum}...")
    try:
        offset = 0
        limit = 50
        all_items = []
        
        while True:
            item_res = session.get_item_list(
                nyplSource="sierra-nypl", 
                bibId=raw_bnum, 
                limit=limit, 
                offset=offset
            )
            
            if item_res.status_code == 200:
                chunk = item_res.json().get('data', [])
                if not chunk:
                    break
                all_items.extend(chunk)
                
                if len(chunk) < limit:
                    break
                offset += limit
            else:
                logging.error(f"Item fetch stopped with status code: {item_res.status_code}")
                break
                
        if not all_items:
            print("No item records found attached to this Bib ID.")
            return

        # 3. EXTRACT AND SORT DATA
        processed_items = []
        for item in all_items:
            barcode = item.get('barcode', 'NO BARCODE')
            call_num = item.get('callNumber', '')
            box_num = extract_box_number(item)
            processed_items.append((barcode, box_num, call_num))
            
        # Sort naturally by the Box/Volume string
        processed_items.sort(key=natural_sort_key)

        # 4. PRINT NEAT TABLE
        print(f"\nPHYSICAL ITEMS / BARCODES ({len(processed_items)} found) - Sorted by Box")
        print("-" * 70)
        print(f"{'BARCODE':<16} | {'VOLUME / BOX':<20} | {'CALL NUMBER'}")
        print("-" * 70)
        
        for barcode, box_num, call_num in processed_items:
            print(f"{barcode:<16} | {box_num:<20} | {call_num}")
            
        print("-" * 70 + "\n")
                
    except Exception as e:
        logging.error(f"Item API query failed: {e}")

if __name__ == '__main__':
    main()