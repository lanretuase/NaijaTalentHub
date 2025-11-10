"""
Job Discovery Module
Searches for relevant jobs across multiple platforms and extracts job details
"""
import requests
import time
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote_plus
from typing import Dict, List, Optional, Any
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
import json

from config import JOB_SEARCH_CONFIG, RATE_LIMITS
from user_profile import profile_manager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class JobPosting:
    """Job posting data structure"""
    title: str
    company: str
    location: str
    description: str
    url: str
    source: str
    posted_date: str
    salary: str = ""
    requirements: List[str] = None
    recruiter_email: str = ""
    recruiter_name: str = ""
    fit_score: float = 0.0
    extracted_date: str = ""
    
    def __post_init__(self):
        if self.requirements is None:
            self.requirements = []
        if not self.extracted_date:
            self.extracted_date = datetime.now().isoformat()

class JobSearcher:
    """Main job search engine"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': RATE_LIMITS['user_agent']
        })
        self.jobs_found = []
        
    def search_all_sources(self, keywords: List[str], location: str = "", max_jobs: int = 100) -> List[JobPosting]:
        """Search all enabled job sources"""
        all_jobs = []
        
        for source_name, source_config in JOB_SEARCH_CONFIG['sources'].items():
            if not source_config['enabled']:
                continue
                
            logger.info(f"Searching {source_name}...")
            
            try:
                jobs = self._search_source(source_name, keywords, location, max_jobs)
                all_jobs.extend(jobs)
                logger.info(f"Found {len(jobs)} jobs from {source_name}")
                
                # Rate limiting
                time.sleep(source_config['rate_limit'])
                
            except Exception as e:
                logger.error(f"Error searching {source_name}: {str(e)}")
                continue
        
        # Remove duplicates and sort by fit score
        unique_jobs = self._remove_duplicates(all_jobs)
        self.jobs_found = sorted(unique_jobs, key=lambda x: x.fit_score, reverse=True)
        
        return self.jobs_found[:max_jobs]
    
    def _search_source(self, source: str, keywords: List[str], location: str, max_jobs: int) -> List[JobPosting]:
        """Search specific job source"""
        if source == "reliefweb":
            return self._search_reliefweb(keywords, location, max_jobs)
        elif source == "devex":
            return self._search_devex(keywords, location, max_jobs)
        elif source == "indeed":
            return self._search_indeed(keywords, location, max_jobs)
        elif source == "linkedin":
            return self._search_linkedin(keywords, location, max_jobs)
        elif source == "ngo_jobs":
            return self._search_ngo_jobs(keywords, location, max_jobs)
        else:
            logger.warning(f"Unknown job source: {source}")
            return []
    
    def _search_reliefweb(self, keywords: List[str], location: str, max_jobs: int) -> List[JobPosting]:
        """Search ReliefWeb for humanitarian jobs"""
        jobs = []
        
        try:
            # ReliefWeb API endpoint
            base_url = "https://api.reliefweb.int/v1/jobs"
            
            # Build search query
            query_terms = " OR ".join(keywords)
            
            params = {
                'appname': 'ats-cv-builder',
                'query[value]': query_terms,
                'query[fields]': ['title', 'body', 'source.name'],
                'filter[field]': 'date.created',
                'filter[value][from]': (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'),
                'limit': min(max_jobs, 20),
                'fields[include]': ['id', 'title', 'body', 'date', 'source', 'url_alias']
            }
            
            if location:
                params['filter[field]'] = 'country.name'
                params['filter[value]'] = location
            
            response = self.session.get(base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            for item in data.get('data', []):
                fields = item.get('fields', {})
                
                job = JobPosting(
                    title=fields.get('title', ''),
                    company=fields.get('source', {}).get('name', ''),
                    location=self._extract_location_from_description(fields.get('body', '')),
                    description=fields.get('body', ''),
                    url=f"https://reliefweb.int/job/{item.get('id')}",
                    source="ReliefWeb",
                    posted_date=fields.get('date', {}).get('created', ''),
                    requirements=self._extract_requirements(fields.get('body', ''))
                )
                
                # Extract recruiter info if available
                job.recruiter_email, job.recruiter_name = self._extract_recruiter_info(job.description)
                
                # Calculate fit score
                job.fit_score = self._calculate_fit_score(job)
                
                jobs.append(job)
                
        except Exception as e:
            logger.error(f"Error searching ReliefWeb: {str(e)}")
        
        return jobs
    
    def _search_devex(self, keywords: List[str], location: str, max_jobs: int) -> List[JobPosting]:
        """Search Devex for development jobs"""
        jobs = []
        
        try:
            base_url = "https://www.devex.com/jobs"
            
            # Build search URL
            search_params = {
                'search': ' '.join(keywords[:3]),  # Limit keywords
                'location': location if location else '',
                'posted': '7'  # Last 7 days
            }
            
            # Remove empty parameters
            search_params = {k: v for k, v in search_params.items() if v}
            
            response = self.session.get(base_url, params=search_params, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job listings (this is a simplified parser)
            job_cards = soup.find_all('div', class_='job-card') or soup.find_all('article', class_='job')
            
            for card in job_cards[:max_jobs]:
                try:
                    title_elem = card.find('h3') or card.find('h2') or card.find('a', class_='job-title')
                    company_elem = card.find('span', class_='company') or card.find('div', class_='organization')
                    location_elem = card.find('span', class_='location') or card.find('div', class_='location')
                    
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    company = company_elem.get_text(strip=True) if company_elem else "Unknown"
                    location_text = location_elem.get_text(strip=True) if location_elem else ""
                    
                    # Get job URL
                    link_elem = title_elem.find('a') or card.find('a')
                    job_url = ""
                    if link_elem and link_elem.get('href'):
                        job_url = urljoin("https://www.devex.com", link_elem['href'])
                    
                    # Get description (may require additional request)
                    description = self._get_job_description(job_url) if job_url else ""
                    
                    job = JobPosting(
                        title=title,
                        company=company,
                        location=location_text,
                        description=description,
                        url=job_url,
                        source="Devex",
                        posted_date=datetime.now().strftime('%Y-%m-%d'),
                        requirements=self._extract_requirements(description)
                    )
                    
                    job.recruiter_email, job.recruiter_name = self._extract_recruiter_info(description)
                    job.fit_score = self._calculate_fit_score(job)
                    
                    jobs.append(job)
                    
                except Exception as e:
                    logger.warning(f"Error parsing job card: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error searching Devex: {str(e)}")
        
        return jobs
    
    def _search_indeed(self, keywords: List[str], location: str, max_jobs: int) -> List[JobPosting]:
        """Search Indeed for jobs"""
        jobs = []
        
        try:
            base_url = "https://indeed.com/jobs"
            
            search_params = {
                'q': ' '.join(keywords[:5]),
                'l': location if location else '',
                'fromage': '7',  # Last 7 days
                'limit': min(max_jobs, 50)
            }
            
            response = self.session.get(base_url, params=search_params, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job listings
            job_cards = soup.find_all('div', class_='job_seen_beacon') or soup.find_all('a', {'data-jk': True})
            
            for card in job_cards[:max_jobs]:
                try:
                    # Extract job details (simplified)
                    title_elem = card.find('h2') or card.find('span', attrs={'title': True})
                    company_elem = card.find('span', class_='companyName') or card.find('a', class_='companyName')
                    
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    company = company_elem.get_text(strip=True) if company_elem else "Unknown"
                    
                    # Get job URL
                    job_url = ""
                    if card.get('href'):
                        job_url = urljoin("https://indeed.com", card['href'])
                    elif card.find('a'):
                        href = card.find('a').get('href')
                        if href:
                            job_url = urljoin("https://indeed.com", href)
                    
                    job = JobPosting(
                        title=title,
                        company=company,
                        location=location,
                        description="",  # Would need additional request
                        url=job_url,
                        source="Indeed",
                        posted_date=datetime.now().strftime('%Y-%m-%d')
                    )
                    
                    job.fit_score = self._calculate_fit_score(job)
                    jobs.append(job)
                    
                except Exception as e:
                    logger.warning(f"Error parsing Indeed job: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error searching Indeed: {str(e)}")
        
        return jobs
    
    def _search_linkedin(self, keywords: List[str], location: str, max_jobs: int) -> List[JobPosting]:
        """Search LinkedIn for jobs (simplified - would need LinkedIn API for full access)"""
        jobs = []
        
        # Note: LinkedIn requires authentication for API access
        # This is a placeholder for the structure
        logger.info("LinkedIn search requires API authentication - returning placeholder results")
        
        # In a real implementation, you would use LinkedIn's API
        # For now, return empty list
        return jobs
    
    def _search_ngo_jobs(self, keywords: List[str], location: str, max_jobs: int) -> List[JobPosting]:
        """Search NGO job sites"""
        jobs = []
        
        try:
            # This would search various NGO job boards
            # Implementation would be similar to other scrapers
            logger.info("NGO job sites search - placeholder implementation")
            
        except Exception as e:
            logger.error(f"Error searching NGO jobs: {str(e)}")
        
        return jobs
    
    def _get_job_description(self, url: str) -> str:
        """Get full job description from job URL"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Common selectors for job descriptions
            desc_selectors = [
                '.job-description',
                '.job-details',
                '.description',
                '#job-description',
                '[class*="description"]'
            ]
            
            for selector in desc_selectors:
                desc_elem = soup.select_one(selector)
                if desc_elem:
                    return desc_elem.get_text(strip=True)
            
            return ""
            
        except Exception as e:
            logger.warning(f"Error getting job description from {url}: {str(e)}")
            return ""
    
    def _extract_requirements(self, description: str) -> List[str]:
        """Extract job requirements from description"""
        requirements = []
        
        if not description:
            return requirements
        
        # Common requirement patterns
        req_patterns = [
            r'(?:requirements?|qualifications?|must have|essential|mandatory):\s*(.+?)(?:\n\n|\n[A-Z]|$)',
            r'(?:required|needed|seeking):\s*(.+?)(?:\n\n|\n[A-Z]|$)',
            r'(?:experience in|knowledge of|proficiency in)\s+(.+?)(?:\.|,|\n)',
        ]
        
        for pattern in req_patterns:
            matches = re.findall(pattern, description, re.IGNORECASE | re.DOTALL)
            for match in matches:
                # Split by common delimiters
                items = re.split(r'[•\n\r\*\-]', match)
                for item in items:
                    item = item.strip()
                    if len(item) > 10 and len(item) < 200:  # Reasonable length
                        requirements.append(item)
        
        return requirements[:10]  # Limit to top 10
    
    def _extract_recruiter_info(self, description: str) -> tuple:
        """Extract recruiter email and name from job description"""
        email = ""
        name = ""
        
        if not description:
            return email, name
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_matches = re.findall(email_pattern, description)
        if email_matches:
            email = email_matches[0]
        
        # Name pattern (before email or contact info)
        if email:
            name_patterns = [
                rf'contact\s+([A-Za-z\s]+)\s+at\s+{re.escape(email)}',
                rf'([A-Za-z\s]+)\s*[:\-]\s*{re.escape(email)}',
                r'contact\s+([A-Za-z\s]+)\s+for',
                r'reach out to\s+([A-Za-z\s]+)'
            ]
            
            for pattern in name_patterns:
                match = re.search(pattern, description, re.IGNORECASE)
                if match:
                    name = match.group(1).strip()
                    break
        
        return email, name
    
    def _extract_location_from_description(self, description: str) -> str:
        """Extract location information from job description"""
        if not description:
            return ""
        
        # Common location patterns
        location_patterns = [
            r'location:\s*([^,\n]+)',
            r'based in\s+([^,\n]+)',
            r'office in\s+([^,\n]+)',
            r'([A-Za-z\s]+,\s*[A-Za-z\s]+)(?:\s|$)'  # City, Country pattern
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _calculate_fit_score(self, job: JobPosting) -> float:
        """Calculate how well the job fits the user profile"""
        if not profile_manager.profile:
            return 0.0
        
        profile = profile_manager.profile
        score = 0.0
        
        # Skills match (40% weight)
        job_text = f"{job.title} {job.description}".lower()
        skill_matches = sum(1 for skill in profile.skills if skill.lower() in job_text)
        skills_score = min(skill_matches / len(profile.skills), 1.0) * 40
        
        # Title match (25% weight)
        title_matches = sum(1 for role in profile.target_roles if role.lower() in job.title.lower())
        title_score = min(title_matches, 1.0) * 25
        
        # Industry match (15% weight)
        industry_matches = sum(1 for industry in profile.industries if industry.lower() in job_text)
        industry_score = min(industry_matches / len(profile.industries), 1.0) * 15
        
        # Location match (10% weight)
        location_score = 10 if profile.location.lower() in job.location.lower() else 5
        
        # Requirements match (10% weight)
        req_text = " ".join(job.requirements).lower()
        req_matches = sum(1 for skill in profile.skills if skill.lower() in req_text)
        req_score = min(req_matches / max(len(job.requirements), 1), 1.0) * 10
        
        total_score = skills_score + title_score + industry_score + location_score + req_score
        return round(min(total_score, 100.0), 1)
    
    def _remove_duplicates(self, jobs: List[JobPosting]) -> List[JobPosting]:
        """Remove duplicate job postings"""
        seen = set()
        unique_jobs = []
        
        for job in jobs:
            # Create a signature for the job
            signature = f"{job.title.lower()}_{job.company.lower()}".replace(" ", "_")
            
            if signature not in seen:
                seen.add(signature)
                unique_jobs.append(job)
        
        return unique_jobs
    
    def save_jobs_to_file(self, filename: str = None) -> str:
        """Save found jobs to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jobs_found_{timestamp}.json"
        
        filepath = f"Data/{filename}"
        
        try:
            # Convert jobs to dictionaries
            jobs_data = []
            for job in self.jobs_found:
                job_dict = {
                    'title': job.title,
                    'company': job.company,
                    'location': job.location,
                    'description': job.description[:500] + "..." if len(job.description) > 500 else job.description,
                    'url': job.url,
                    'source': job.source,
                    'posted_date': job.posted_date,
                    'salary': job.salary,
                    'requirements': job.requirements,
                    'recruiter_email': job.recruiter_email,
                    'recruiter_name': job.recruiter_name,
                    'fit_score': job.fit_score,
                    'extracted_date': job.extracted_date
                }
                jobs_data.append(job_dict)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(jobs_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved {len(jobs_data)} jobs to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving jobs to file: {str(e)}")
            return ""

def search_jobs(keywords: List[str] = None, location: str = "", max_jobs: int = 50) -> List[JobPosting]:
    """Main function to search for jobs"""
    
    # Load user profile to get target roles if no keywords provided
    if not keywords:
        profile = profile_manager.load_profile()
        if profile and profile.target_roles:
            keywords = profile.target_roles
        else:
            keywords = ["Programme Manager", "Project Manager", "Development"]
    
    # Initialize searcher and search
    searcher = JobSearcher()
    jobs = searcher.search_all_sources(keywords, location, max_jobs)
    
    # Save results
    if jobs:
        searcher.save_jobs_to_file()
    
    return jobs

if __name__ == "__main__":
    print("ATS CV Builder - Job Discovery")
    print("=" * 50)
    
    # Test job search
    test_keywords = ["Programme Manager", "Project Coordinator", "Social Development"]
    jobs = search_jobs(test_keywords, "Nigeria", 20)
    
    print(f"\nFound {len(jobs)} jobs:")
    for i, job in enumerate(jobs[:5], 1):
        print(f"\n{i}. {job.title}")
        print(f"   Company: {job.company}")
        print(f"   Location: {job.location}")
        print(f"   Source: {job.source}")
        print(f"   Fit Score: {job.fit_score}%")
        if job.recruiter_email:
            print(f"   Recruiter: {job.recruiter_name} ({job.recruiter_email})")
