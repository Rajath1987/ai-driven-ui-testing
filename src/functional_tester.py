"""Functional testing utilities."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time

class FunctionalTester:
    """Performs functional testing on web pages."""
    
    def __init__(self, driver):
        """Initialize functional tester."""
        self.driver = driver
        self.results = []
    
    def test_page_load(self, url, timeout=30):
        """Test if page loads successfully."""
        try:
            start_time = time.time()
            self.driver.get(url)
            
            # Wait for page to be ready
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.execute_script('return document.readyState') == 'complete'
            )
            
            load_time = (time.time() - start_time) * 1000  # Convert to ms
            
            return {
                'test': 'page_load',
                'status': 'passed',
                'load_time_ms': load_time,
                'url': url,
                'title': self.driver.title
            }
        except TimeoutException:
            return {
                'test': 'page_load',
                'status': 'failed',
                'error': 'Page load timeout',
                'url': url
            }
        except Exception as e:
            return {
                'test': 'page_load',
                'status': 'failed',
                'error': str(e),
                'url': url
            }
    
    def test_links(self):
        """Test all links on current page."""
        results = []
        try:
            links = self.driver.find_elements(By.TAG_NAME, 'a')
            
            broken_links = []
            total_links = len(links)
            
            for link in links[:20]:  # Test first 20 links
                try:
                    href = link.get_attribute('href')
                    if href and href.startswith('http'):
                        # Just check if link exists, don't navigate
                        is_visible = link.is_displayed()
                        if not is_visible:
                            broken_links.append(href)
                except:
                    pass
            
            return {
                'test': 'links',
                'status': 'passed' if len(broken_links) == 0 else 'warning',
                'total_links': total_links,
                'broken_links': len(broken_links),
                'broken_urls': broken_links[:5]  # First 5
            }
        except Exception as e:
            return {
                'test': 'links',
                'status': 'failed',
                'error': str(e)
            }
    
    def test_forms(self):
        """Test forms on current page."""
        try:
            forms = self.driver.find_elements(By.TAG_NAME, 'form')
            form_details = []
            
            for i, form in enumerate(forms):
                inputs = form.find_elements(By.TAG_NAME, 'input')
                buttons = form.find_elements(By.TAG_NAME, 'button')
                
                form_details.append({
                    'form_index': i,
                    'input_count': len(inputs),
                    'button_count': len(buttons),
                    'has_submit': any(btn.get_attribute('type') == 'submit' for btn in buttons)
                })
            
            return {
                'test': 'forms',
                'status': 'passed',
                'form_count': len(forms),
                'forms': form_details
            }
        except Exception as e:
            return {
                'test': 'forms',
                'status': 'failed',
                'error': str(e)
            }
    
    def test_console_errors(self):
        """Check for JavaScript console errors."""
        try:
            logs = self.driver.get_log('browser')
            errors = [log for log in logs if log['level'] == 'SEVERE']
            
            return {
                'test': 'console_errors',
                'status': 'passed' if len(errors) == 0 else 'warning',
                'error_count': len(errors),
                'errors': [e['message'] for e in errors[:5]]
            }
        except Exception as e:
            return {
                'test': 'console_errors',
                'status': 'skipped',
                'error': 'Browser logs not available'
            }
    
    def test_responsive_elements(self):
        """Test if key elements are present and visible."""
        try:
            # Check common elements
            elements_to_check = {
                'navigation': ['nav', 'header', '[role="navigation"]'],
                'main_content': ['main', '[role="main"]', '.content', '#content'],
                'footer': ['footer', '[role="contentinfo"]']
            }
            
            found_elements = {}
            
            for element_type, selectors in elements_to_check.items():
                found = False
                for selector in selectors:
                    try:
                        if selector.startswith('['):
                            element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        elif selector.startswith('.') or selector.startswith('#'):
                            element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        else:
                            element = self.driver.find_element(By.TAG_NAME, selector)
                        
                        if element.is_displayed():
                            found = True
                            break
                    except:
                        continue
                
                found_elements[element_type] = found
            
            return {
                'test': 'responsive_elements',
                'status': 'passed',
                'elements': found_elements
            }
        except Exception as e:
            return {
                'test': 'responsive_elements',
                'status': 'failed',
                'error': str(e)
            }
    
    def get_page_metrics(self):
        """Get performance metrics using Navigation Timing API."""
        try:
            timing = self.driver.execute_script("""
                var timing = window.performance.timing;
                return {
                    'load_time': timing.loadEventEnd - timing.navigationStart,
                    'dom_ready': timing.domContentLoadedEventEnd - timing.navigationStart,
                    'response_time': timing.responseEnd - timing.requestStart
                };
            """)
            
            return {
                'test': 'performance',
                'status': 'passed',
                'metrics': timing
            }
        except Exception as e:
            return {
                'test': 'performance',
                'status': 'failed',
                'error': str(e)
            }
    
    def run_all_tests(self, url):
        """Run all functional tests on a page."""
        results = []
        
        # Load page
        load_result = self.test_page_load(url)
        results.append(load_result)
        
        if load_result['status'] == 'passed':
            # Run other tests
            results.append(self.test_links())
            results.append(self.test_forms())
            results.append(self.test_console_errors())
            results.append(self.test_responsive_elements())
            results.append(self.get_page_metrics())
        
        return results
