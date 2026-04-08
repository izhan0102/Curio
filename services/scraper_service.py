import requests
from bs4 import BeautifulSoup
import time
from scholarly import scholarly

class ScraperService:
    @staticmethod
    def search_google_scholar(query, max_results=5):
        """Search Google Scholar for papers"""
        try:
            results = []
            search_query = scholarly.search_pubs(query)
            
            for i, paper in enumerate(search_query):
                if i >= max_results:
                    break
                
                results.append({
                    'title': paper.get('bib', {}).get('title', 'Unknown'),
                    'authors': paper.get('bib', {}).get('author', []),
                    'year': paper.get('bib', {}).get('pub_year', 'Unknown'),
                    'abstract': paper.get('bib', {}).get('abstract', ''),
                    'url': paper.get('pub_url', ''),
                    'citations': paper.get('num_citations', 0),
                    'source': 'Google Scholar'
                })
                time.sleep(1)
            
            return results
        except Exception as e:
            print(f"Google Scholar error: {str(e)}")
            return []
    
    @staticmethod
    def search_arxiv(query, max_results=5):
        """Search arXiv for papers using API"""
        try:
            results = []
            base_url = 'http://export.arxiv.org/api/query?'
            search_query = f'search_query=all:{query}&start=0&max_results={max_results}'
            
            response = requests.get(base_url + search_query, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'xml')
                entries = soup.find_all('entry')
                
                for entry in entries:
                    title = entry.find('title').text.strip() if entry.find('title') else 'Unknown'
                    authors = [author.find('name').text for author in entry.find_all('author')]
                    published = entry.find('published').text[:4] if entry.find('published') else 'Unknown'
                    summary = entry.find('summary').text.strip() if entry.find('summary') else ''
                    pdf_link = entry.find('id').text.replace('abs', 'pdf') if entry.find('id') else ''
                    
                    results.append({
                        'title': title,
                        'authors': authors,
                        'year': published,
                        'abstract': summary,
                        'url': pdf_link,
                        'source': 'arXiv'
                    })
            
            return results
        except Exception as e:
            print(f"arXiv error: {str(e)}")
            return []
    
    @staticmethod
    def search_semantic_scholar(query, max_results=5):
        """Search Semantic Scholar for papers"""
        try:
            results = []
            url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={query}&limit={max_results}&fields=title,authors,year,abstract,url,citationCount"
            
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                for paper in data.get('data', []):
                    results.append({
                        'title': paper.get('title', 'Unknown'),
                        'authors': [author.get('name', 'Unknown') for author in paper.get('authors', [])],
                        'year': paper.get('year', 'Unknown'),
                        'abstract': paper.get('abstract', ''),
                        'url': paper.get('url', ''),
                        'citations': paper.get('citationCount', 0),
                        'source': 'Semantic Scholar'
                    })
            
            return results
        except Exception as e:
            print(f"Semantic Scholar error: {str(e)}")
            return []
    
    @staticmethod
    def search_springer(query, api_key=None, max_results=5):
        """Search Springer API for papers"""
        if not api_key:
            return []
        
        try:
            url = f"http://api.springernature.com/meta/v2/json?q={query}&api_key={api_key}&p={max_results}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for record in data.get('records', [])[:max_results]:
                    results.append({
                        'title': record.get('title', 'Unknown'),
                        'authors': record.get('creators', []),
                        'year': record.get('publicationDate', 'Unknown'),
                        'abstract': record.get('abstract', ''),
                        'url': record.get('url', [{}])[0].get('value', ''),
                        'source': 'Springer'
                    })
                
                return results
        except Exception as e:
            print(f"Springer error: {str(e)}")
            return []
    
    @staticmethod
    def scrape_web_content(url):
        """Scrape content from a given URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                text = soup.get_text()
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)
                
                return text[:5000]  # Limit to first 5000 chars
        except Exception as e:
            print(f"Web scraping error: {str(e)}")
            return ""
