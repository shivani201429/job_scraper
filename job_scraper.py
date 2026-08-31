import requests
from bs4 import BeautifulSoup
import json
import csv
import time
from datetime import datetime
from typing import List, Dict
import logging
import os

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class JobScraper:
    def __init__(self, output_dir='output'):
        self.output_dir = output_dir
        self.jobs = []
        self.base_url = "https://www.timesjobs.com/candidate/job-search.html"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
    def fetch_page(self, url: str, retries=3):
        """Fetch webpage with retry logic and error handling"""
        for attempt in range(retries):
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                return response
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    logger.error(f"Failed to fetch {url} after {retries} attempts")
                    return None
    
    def parse_jobs(self, html_content: str) -> List[Dict]:
        """Parse job listings from HTML"""
        soup = BeautifulSoup(html_content, 'html.parser')
        jobs = []
        job_cards = soup.find_all('li', class_='clearfix')
        
        for card in job_cards:
            try:
                title_elem = card.find('a', class_='jobTitle')
                company_elem = card.find('a', class_='companyName')
                location_elem = card.find('span', class_='jobLocation')
                exp_elem = card.find('span', class_='expJobcard')
                date_elem = card.find('span', class_='jobCardDate')
                
                job_data = {
                    'title': title_elem.text.strip() if title_elem else 'N/A',
                    'company': company_elem.text.strip() if company_elem else 'N/A',
                    'location': location_elem.text.strip() if location_elem else 'N/A',
                    'experience': exp_elem.text.strip() if exp_elem else 'N/A',
                    'skills': [skill.strip() for skill in card.find_all('span', class_='skills') if card.find_all('span', class_='skills')],
                    'posted_date': date_elem.text.strip() if date_elem else 'N/A',
                    'scraped_at': datetime.now().isoformat()
                }
                jobs.append(job_data)
                logger.info(f"✓ Parsed: {job_data['title']} at {job_data['company']}")
            except Exception as e:
                logger.error(f"✗ Error parsing job card: {e}")
                continue
        
        return jobs
    
    def scrape(self, pages=1):
        """Main scraping function"""
        logger.info(f"🚀 Starting scrape for {pages} page(s)...")
        
        for page in range(pages):
            url = f"{self.base_url}?page={page + 1}"
            logger.info(f"📄 Fetching page {page + 1}...")
            
            response = self.fetch_page(url)
            if response is None:
                continue
            
            jobs = self.parse_jobs(response.text)
            self.jobs.extend(jobs)
            
            time.sleep(2)
        
        logger.info(f"✓ Total jobs scraped: {len(self.jobs)}")
        return self.jobs
    
    def save_to_json(self, filename='jobs.json'):
        """Save to JSON"""
        filepath = f"{self.output_dir}/{filename}"
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.jobs, f, indent=2, ensure_ascii=False)
            logger.info(f"✓ Saved JSON: {filepath}")
        except Exception as e:
            logger.error(f"✗ Error saving JSON: {e}")
    
    def save_to_csv(self, filename='jobs.csv'):
        """Save to CSV"""
        filepath = f"{self.output_dir}/{filename}"
        try:
            if not self.jobs:
                logger.warning("No jobs to save")
                return
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['title', 'company', 'location', 'experience', 'posted_date', 'scraped_at'])
                writer.writeheader()
                for job in self.jobs:
                    writer.writerow({
                        'title': job['title'],
                        'company': job['company'],
                        'location': job['location'],
                        'experience': job['experience'],
                        'posted_date': job['posted_date'],
                        'scraped_at': job['scraped_at']
                    })
            logger.info(f"✓ Saved CSV: {filepath}")
        except Exception as e:
            logger.error(f"✗ Error saving CSV: {e}")
    
    def generate_report(self, filename='report.txt'):
        """Generate summary statistics report"""
        if not self.jobs:
            logger.warning("No data for report")
            return
        
        filepath = f"{self.output_dir}/{filename}"
        
        unique_companies = len(set(job['company'] for job in self.jobs))
        unique_locations = len(set(job['location'] for job in self.jobs))
        
        all_skills = []
        for job in self.jobs:
            all_skills.extend(job.get('skills', []))
        
        top_skills = {}
        for skill in all_skills:
            top_skills[skill] = top_skills.get(skill, 0) + 1
        
        top_skills_sorted = sorted(top_skills.items(), key=lambda x: x[1], reverse=True)[:10]
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("=" * 70 + "\n")
                f.write("                    JOB SCRAPING SUMMARY REPORT\n")
                f.write("=" * 70 + "\n\n")
                
                f.write(f"Scraping Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Jobs Scraped: {len(self.jobs)}\n")
                f.write(f"Unique Companies: {unique_companies}\n")
                f.write(f"Unique Locations: {unique_locations}\n")
                f.write(f"Total Unique Skills Found: {len(top_skills)}\n\n")
                
                f.write("TOP 10 MOST DEMANDED SKILLS:\n")
                f.write("-" * 70 + "\n")
                for i, (skill, count) in enumerate(top_skills_sorted, 1):
                    percentage = (count / len(self.jobs)) * 100
                    f.write(f"{i:2d}. {skill:30s} : {count:3d} jobs ({percentage:.1f}%)\n")
                
                f.write("\n" + "=" * 70 + "\n")
            
            logger.info(f"✓ Report generated: {filepath}")
        except Exception as e:
            logger.error(f"✗ Error generating report: {e}")


if __name__ == "__main__":
    os.makedirs('output', exist_ok=True)
    
    scraper = JobScraper()
    scraper.scrape(pages=1)
    scraper.save_to_json()
    scraper.save_to_csv()
    scraper.generate_report()
    
    print("\n" + "=" * 70)
    print("✅ SCRAPING COMPLETE!")
    print("=" * 70)
    print("\n📂 Output files created:")
    print("   • output/jobs.json")
    print("   • output/jobs.csv")
    print("   • output/report.txt")
    print("\n💾 Ready to push to GitHub!\n")