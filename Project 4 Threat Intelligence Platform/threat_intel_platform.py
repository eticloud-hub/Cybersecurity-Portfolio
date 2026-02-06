import requests
import pandas as pd
import pymongo
from pymongo import MongoClient, ASCENDING
import io
import sys

class ThreatIntelDB:
    def __init__(self):
        # Connect to MongoDB
        try:
            self.client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
            self.db = self.client["threat_intel"]
            self.collection = self.db["malware_feeds"]
            # Check connection
            self.client.server_info()
            print("[INFO] Connected to MongoDB (threat_intel.malware_feeds).")
            self._ensure_indexes()
        except pymongo.errors.ServerSelectionTimeoutError:
            print("[CRITICAL] Could not connect to MongoDB. Is the server running?")
            print("  -> Windows: Open Services > Start 'MongoDB Server'")
            print("  -> Manual: Run 'mongod' in a terminal.")
            sys.exit(1)

    def _ensure_indexes(self):
        # Create a unique index on 'ioc' (Indicator of Compromise) to prevent duplicates
        self.collection.create_index([("ioc", ASCENDING)], unique=True)
        print("[INFO] Database indexes verified.")

    def insert_threats(self, threats):
        if not threats:
            return 0, 0
        
        added = 0
        updated = 0
        
        # Use bulk write for performance
        operations = []
        for threat in threats:
            # Update the entry if it exists, otherwise insert it (Upsert)
            operations.append(
                pymongo.UpdateOne(
                    {"ioc": threat["ioc"]}, 
                    {"$set": threat}, 
                    upsert=True
                )
            )
            
        if operations:
            result = self.collection.bulk_write(operations)
            added = result.upserted_count
            updated = result.modified_count
            
        return added, updated

    def search_threat(self, keyword):
        # Search for URLs containing the keyword (regex search)
        query = {"ioc": {"$regex": keyword, "$options": "i"}}
        results = list(self.collection.find(query).limit(5))
        return results

class ThreatIntelPlatform:
    def __init__(self):
        self.db = ThreatIntelDB()

    def fetch_urlhaus_data(self):
        print("\n[INFO] Fetching data from URLHaus (Abuse.ch)...")
        url = "https://urlhaus.abuse.ch/downloads/csv_recent/"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            
            clean_lines = [line for line in response.text.splitlines() if not line.startswith('#')]
            clean_csv = "\n".join(clean_lines)
            
            col_names = ['id', 'dateadded', 'url', 'url_status', 'last_online', 'threat', 'tags', 'urlhaus_link', 'reporter']
            df = pd.read_csv(io.StringIO(clean_csv), names=col_names, header=None)

            normalized_data = []
            for index, row in df.iterrows():
                if pd.isna(row['url']):
                    continue
                    
                entry = {
                    "date_added": row['dateadded'],
                    "ioc": row['url'],
                    "threat_status": row['threat'],
                    "tags": row['tags'] if pd.notna(row['tags']) else "unknown",
                    "source": "URLHaus"
                }
                normalized_data.append(entry)
            
            print(f"[INFO] Processed {len(normalized_data)} raw entries.")
            return normalized_data

        except Exception as e:
            print(f"[ERROR] Failed to fetch data: {e}")
            return []

    def run(self):
        threats = self.fetch_urlhaus_data()
        
        if threats:
            print("[INFO] Inserting data into MongoDB...")
            added, updated = self.db.insert_threats(threats)
            print(f"[SUCCESS] Import Complete. New Threats: {added} | Updated: {updated}")
        else:
            print("[WARN] No threats to import.")

        while True:
            print("\n" + "="*40)
            keyword = input("Enter search keyword (or 'q' to quit): ").strip()
            if keyword.lower() == 'q':
                break
            
            results = self.db.search_threat(keyword)
            if results:
                print(f"\n[FOUND] Top {len(results)} matches:")
                for r in results:
                    print(f" - [{r.get('date_added')}] {r['ioc']} ({r['tags']})")
            else:
                print("   No matches found.")

if __name__ == "__main__":
    app = ThreatIntelPlatform()
    app.run()