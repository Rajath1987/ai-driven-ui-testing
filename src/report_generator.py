"""Report generation utilities."""
import os
import json
from datetime import datetime
from jinja2 import Template
import pandas as pd

class ReportGenerator:
    """Generates HTML and Excel reports."""
    
    def __init__(self, output_dir='reports'):
        """Initialize report generator."""
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_html_report(self, results, filename='test_report.html'):
        """Generate HTML report."""
        template = self._get_html_template()
        
        html_content = template.render(
            results=results,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_pages=len(results.get('pages', [])),
            passed=sum(1 for p in results.get('pages', []) if p.get('visual_comparison', {}).get('passed', False)),
            failed=sum(1 for p in results.get('pages', []) if not p.get('visual_comparison', {}).get('passed', True))
        )
        
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"HTML report generated: {filepath}")
        return filepath
    
    def generate_json_report(self, results, filename='test_report.json'):
        """Generate JSON report."""
        filepath = os.path.join(self.output_dir, filename)
        
        # Convert numpy types to native Python types for JSON serialization
        def convert_to_json_serializable(obj):
            try:
                import numpy as np
                # Handle numpy types (compatible with NumPy 2.0+)
                if hasattr(np, 'integer') and isinstance(obj, np.integer):
                    return int(obj)
                elif hasattr(np, 'floating') and isinstance(obj, np.floating):
                    return float(obj)
                elif hasattr(np, 'bool_') and isinstance(obj, np.bool_):
                    return bool(obj)
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
            except ImportError:
                pass
            
            if isinstance(obj, dict):
                return {k: convert_to_json_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_json_serializable(item) for item in obj]
            return obj
        
        serializable_results = convert_to_json_serializable(results)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, indent=2)
        
        print(f"JSON report generated: {filepath}")
        return filepath
    
    def generate_excel_report(self, results, filename='test_report.xlsx'):
        """Generate Excel report."""
        pages_data = []
        
        for page in results.get('pages', []):
            pages_data.append({
                'URL': page.get('url', 'N/A'),
                'Visual Similarity': f"{page.get('visual_comparison', {}).get('similarity', 0) * 100:.2f}%",
                'Visual Test': 'PASS' if page.get('visual_comparison', {}).get('passed', False) else 'FAIL',
                'Load Time (Preprod)': page.get('preprod_functional', {}).get('load_time_ms', 'N/A'),
                'Load Time (Prod)': page.get('prod_functional', {}).get('load_time_ms', 'N/A'),
                'Console Errors (Preprod)': page.get('preprod_functional', {}).get('console_errors', 0),
                'Console Errors (Prod)': page.get('prod_functional', {}).get('console_errors', 0),
            })
        
        df = pd.DataFrame(pages_data)
        
        filepath = os.path.join(self.output_dir, filename)
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Test Results', index=False)
            
            # Add summary sheet
            summary_data = {
                'Metric': ['Total Pages', 'Passed', 'Failed', 'Success Rate'],
                'Value': [
                    len(results.get('pages', [])),
                    sum(1 for p in results.get('pages', []) if p.get('visual_comparison', {}).get('passed', False)),
                    sum(1 for p in results.get('pages', []) if not p.get('visual_comparison', {}).get('passed', True)),
                    f"{(sum(1 for p in results.get('pages', []) if p.get('visual_comparison', {}).get('passed', False)) / max(len(results.get('pages', [])), 1) * 100):.2f}%"
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        print(f"Excel report generated: {filepath}")
        return filepath
    
    def _get_html_template(self):
        """Get HTML template for report."""
        template_str = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI-Driven Test Report</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; padding: 20px; }
        .container { max-width: 1400px; margin: 0 auto; background: white; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px 10px 0 0; }
        .header h1 { font-size: 32px; margin-bottom: 10px; }
        .header p { opacity: 0.9; font-size: 14px; }
        .summary { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; padding: 30px; }
        .summary-card { background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #667eea; }
        .summary-card h3 { color: #666; font-size: 14px; margin-bottom: 10px; }
        .summary-card .value { font-size: 32px; font-weight: bold; color: #333; }
        .content { padding: 0 30px 30px; }
        .page-result { background: #f8f9fa; padding: 20px; margin-bottom: 20px; border-radius: 8px; border-left: 4px solid #28a745; }
        .page-result.failed { border-left-color: #dc3545; }
        .page-result h3 { color: #333; margin-bottom: 15px; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; margin-top: 15px; }
        .metric { background: white; padding: 15px; border-radius: 6px; }
        .metric-label { color: #666; font-size: 12px; margin-bottom: 5px; }
        .metric-value { font-size: 18px; font-weight: bold; color: #333; }
        .badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: bold; }
        .badge.pass { background: #d4edda; color: #155724; }
        .badge.fail { background: #f8d7da; color: #721c24; }
        .footer { text-align: center; padding: 20px; color: #666; font-size: 14px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 AI-Driven Test Report</h1>
            <p>Preprod vs Production Comparison | Generated: {{ timestamp }}</p>
        </div>
        
        <div class="summary">
            <div class="summary-card">
                <h3>Total Pages Tested</h3>
                <div class="value">{{ total_pages }}</div>
            </div>
            <div class="summary-card">
                <h3>Tests Passed</h3>
                <div class="value" style="color: #28a745;">{{ passed }}</div>
            </div>
            <div class="summary-card">
                <h3>Tests Failed</h3>
                <div class="value" style="color: #dc3545;">{{ failed }}</div>
            </div>
            <div class="summary-card">
                <h3>Success Rate</h3>
                <div class="value" style="color: #667eea;">{{ "%.1f"|format((passed / total_pages * 100) if total_pages > 0 else 0) }}%</div>
            </div>
        </div>
        
        <div class="content">
            <h2 style="margin-bottom: 20px;">Test Results by Page</h2>
            
            {% for page in results.pages %}
            <div class="page-result {% if not page.visual_comparison.passed %}failed{% endif %}">
                <h3>{{ page.url }}</h3>
                <span class="badge {% if page.visual_comparison.passed %}pass{% else %}fail{% endif %}">
                    {% if page.visual_comparison.passed %}✓ PASSED{% else %}✗ FAILED{% endif %}
                </span>
                
                <div class="metrics">
                    <div class="metric">
                        <div class="metric-label">Visual Similarity</div>
                        <div class="metric-value">{{ "%.2f"|format(page.visual_comparison.similarity * 100) }}%</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Load Time (Preprod)</div>
                        <div class="metric-value">{{ "%.0f"|format(page.preprod_functional.load_time_ms) }} ms</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Load Time (Prod)</div>
                        <div class="metric-value">{{ "%.0f"|format(page.prod_functional.load_time_ms) }} ms</div>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
        
        <div class="footer">
            <p>Generated by AI-Driven Testing Framework | © 2025</p>
        </div>
    </div>
</body>
</html>
"""
        return Template(template_str)
