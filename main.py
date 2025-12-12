"""Main test execution script."""
import os
import sys
import time
from datetime import datetime
from config.config import Config
from src.browser_manager import BrowserManager
from src.page_crawler import PageCrawler
from src.visual_comparator import VisualComparator
from src.functional_tester import FunctionalTester
from src.ai_analyzer import AIAnalyzer
from src.report_generator import ReportGenerator
import io

def normalize_url_for_filename(url):
    """Convert URL to safe filename."""
    import re
    safe_name = re.sub(r'[^\w\-_]', '_', url)
    safe_name = safe_name.replace('http_', '').replace('https_', '')
    return safe_name[:100]  # Limit length

def test_single_page(url_preprod, url_prod, page_identifier):
    """Test a single page comparison."""
    print(f"\n{'='*80}")
    print(f"Testing: {page_identifier}")
    print(f"{'='*80}")
    
    results = {
        'url': page_identifier,
        'preprod_url': url_preprod,
        'prod_url': url_prod,
        'timestamp': datetime.now().isoformat()
    }
    
    # Create screenshot paths
    safe_name = normalize_url_for_filename(page_identifier)
    preprod_screenshot = os.path.join(Config.SCREENSHOTS_DIR, 'preprod', f'{safe_name}.png')
    prod_screenshot = os.path.join(Config.SCREENSHOTS_DIR, 'prod', f'{safe_name}.png')
    diff_screenshot = os.path.join(Config.SCREENSHOTS_DIR, 'diff', f'{safe_name}.png')
    
    # Test Preprod
    print("\n[1/4] Testing Preprod environment...")
    with BrowserManager() as driver:
        tester = FunctionalTester(driver)
        preprod_results = tester.run_all_tests(url_preprod)
        
        # Capture screenshot
        comparator = VisualComparator()
        comparator.simple_capture(driver, preprod_screenshot)
        
        # Extract key metrics
        preprod_summary = {
            'load_time_ms': next((r['load_time_ms'] for r in preprod_results if r['test'] == 'page_load'), 0),
            'console_errors': next((r['error_count'] for r in preprod_results if r['test'] == 'console_errors'), 0),
            'status': 'passed' if all(r.get('status') != 'failed' for r in preprod_results) else 'failed'
        }
    
    # Test Prod
    print("\n[2/4] Testing Production environment...")
    with BrowserManager() as driver:
        tester = FunctionalTester(driver)
        prod_results = tester.run_all_tests(url_prod)
        
        # Capture screenshot
        comparator.simple_capture(driver, prod_screenshot)
        
        # Extract key metrics
        prod_summary = {
            'load_time_ms': next((r['load_time_ms'] for r in prod_results if r['test'] == 'page_load'), 0),
            'console_errors': next((r['error_count'] for r in prod_results if r['test'] == 'console_errors'), 0),
            'status': 'passed' if all(r.get('status') != 'failed' for r in prod_results) else 'failed'
        }
    
    # Visual Comparison
    print("\n[3/4] Comparing screenshots...")
    visual_comparison = comparator.compare_images(preprod_screenshot, prod_screenshot, diff_screenshot)
    
    # Compile results
    results['preprod_functional'] = preprod_summary
    results['prod_functional'] = prod_summary
    results['visual_comparison'] = visual_comparison
    results['screenshots'] = {
        'preprod': preprod_screenshot,
        'prod': prod_screenshot,
        'diff': diff_screenshot if visual_comparison.get('diff_path') else None
    }
    
    # Print summary
    print(f"\n[4/4] Results:")
    print(f"  Visual Similarity: {visual_comparison.get('similarity', 0)*100:.2f}%")
    print(f"  Visual Test: {'✓ PASSED' if visual_comparison.get('passed') else '✗ FAILED'}")
    print(f"  Preprod Load Time: {preprod_summary['load_time_ms']:.0f}ms")
    print(f"  Prod Load Time: {prod_summary['load_time_ms']:.0f}ms")
    
    return results

def main():
    """Main execution function."""
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║         AI-Driven Testing Framework                            ║
    ║         Preprod vs Production Comparison                       ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Create necessary directories
    Config.create_directories()
    
    # Get URLs from config
    preprod_base = Config.PREPROD_URL
    prod_base = Config.PROD_URL
    
    print(f"\nConfiguration:")
    print(f"  Preprod URL: {preprod_base}")
    print(f"  Prod URL: {prod_base}")
    print(f"  Browser: {Config.BROWSER}")
    print(f"  Headless: {Config.HEADLESS}")
    
    # Discover pages
    print(f"\n{'='*80}")
    print("PHASE 1: Discovering Pages")
    print(f"{'='*80}")
    
    pages_to_test = []
    
    # Option 1: Crawl to discover pages (commented out for faster testing)
    # with BrowserManager() as driver:
    #     crawler = PageCrawler(driver, preprod_base, max_pages=10)
    #     discovered_pages = crawler.crawl()
    #     pages_to_test = discovered_pages[:5]  # Test first 5 pages
    
    # Option 2: Test common pages (faster)
    print("Testing common pages...")
    pages_to_test = [
        ('/', preprod_base, prod_base),
        ('/about', f"{preprod_base}/about", f"{prod_base}/about"),
        ('/contact', f"{preprod_base}/contact", f"{prod_base}/contact"),
        ('/products', f"{preprod_base}/products", f"{prod_base}/products"),
        ('/services', f"{preprod_base}/services", f"{prod_base}/services"),
    ]
    
    print(f"Found {len(pages_to_test)} pages to test")
    
    # Run tests
    print(f"\n{'='*80}")
    print("PHASE 2: Running Tests")
    print(f"{'='*80}")
    
    all_results = []
    
    for i, page_info in enumerate(pages_to_test, 1):
        if isinstance(page_info, tuple):
            page_id, url_preprod, url_prod = page_info
        else:
            page_id = page_info.replace(preprod_base, '')
            url_preprod = page_info
            url_prod = page_info.replace(preprod_base, prod_base)
        
        print(f"\nProgress: {i}/{len(pages_to_test)}")
        
        try:
            result = test_single_page(url_preprod, url_prod, page_id)
            all_results.append(result)
        except Exception as e:
            print(f"Error testing {page_id}: {e}")
            all_results.append({
                'url': page_id,
                'error': str(e),
                'status': 'error'
            })
        
        time.sleep(2)  # Brief pause between tests
    
    # AI Analysis
    print(f"\n{'='*80}")
    print("PHASE 3: AI Analysis")
    print(f"{'='*80}")
    
    analyzer = AIAnalyzer()
    ai_analysis = analyzer.analyze_differences({'pages': all_results})
    
    # Generate Reports
    print(f"\n{'='*80}")
    print("PHASE 4: Generating Reports")
    print(f"{'='*80}")
    
    report_data = {
        'pages': all_results,
        'ai_analysis': ai_analysis.get('analysis', 'No AI analysis available'),
        'summary': {
            'total_pages': len(all_results),
            'passed': sum(1 for r in all_results if r.get('visual_comparison', {}).get('passed', False)),
            'failed': sum(1 for r in all_results if not r.get('visual_comparison', {}).get('passed', True)),
            'timestamp': datetime.now().isoformat()
        }
    }
    
    generator = ReportGenerator()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    html_report = generator.generate_html_report(report_data, f'report_{timestamp}.html')
    json_report = generator.generate_json_report(report_data, f'report_{timestamp}.json')
    excel_report = generator.generate_excel_report(report_data, f'report_{timestamp}.xlsx')
    
    # Final Summary
    print(f"\n{'='*80}")
    print("TEST EXECUTION COMPLETE")
    print(f"{'='*80}")
    print(f"\nResults Summary:")
    print(f"  Total Pages: {report_data['summary']['total_pages']}")
    print(f"  Passed: {report_data['summary']['passed']}")
    print(f"  Failed: {report_data['summary']['failed']}")
    print(f"  Success Rate: {(report_data['summary']['passed'] / max(report_data['summary']['total_pages'], 1) * 100):.1f}%")
    
    print(f"\nReports Generated:")
    print(f"  📄 HTML: {html_report}")
    print(f"  📊 Excel: {excel_report}")
    print(f"  📋 JSON: {json_report}")
    
    print(f"\nScreenshots saved in: {Config.SCREENSHOTS_DIR}")
    print("\n✨ All done! Thank you for using AI-Driven Testing Framework ✨\n")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test execution interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
