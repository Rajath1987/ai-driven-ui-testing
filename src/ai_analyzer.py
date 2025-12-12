"""AI-powered analysis using LLM APIs."""
import json
from config.config import Config

class AIAnalyzer:
    """AI-powered test analysis using LLMs."""
    
    def __init__(self, api_key=None, provider='openai'):
        """Initialize AI analyzer."""
        self.api_key = api_key or Config.OPENAI_API_KEY
        self.provider = provider
        self.client = None
        
        if self.api_key and self.provider == 'openai':
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            except ImportError:
                print("OpenAI package not installed. AI analysis will be disabled.")
        elif self.api_key and self.provider == 'anthropic':
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.api_key)
            except ImportError:
                print("Anthropic package not installed. AI analysis will be disabled.")
    
    def analyze_differences(self, comparison_results):
        """Analyze comparison results using AI."""
        if not self.client:
            return {
                'analysis': 'AI analysis unavailable (no API key configured)',
                'severity': 'info'
            }
        
        try:
            prompt = self._create_analysis_prompt(comparison_results)
            
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a QA expert analyzing differences between preprod and production environments."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=1000
                )
                analysis = response.choices[0].message.content
            
            elif self.provider == 'anthropic':
                response = self.client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=1000,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                analysis = response.content[0].text
            
            return {
                'analysis': analysis,
                'severity': self._extract_severity(analysis)
            }
        
        except Exception as e:
            return {
                'analysis': f'AI analysis failed: {str(e)}',
                'severity': 'error'
            }
    
    def _create_analysis_prompt(self, results):
        """Create prompt for AI analysis."""
        summary = json.dumps(results, indent=2)
        
        prompt = f"""
Analyze the following test results comparing preprod and production environments:

{summary}

Please provide:
1. Summary of critical differences
2. Risk assessment (High/Medium/Low)
3. Recommendations for the development team
4. Potential impact on users

Keep the analysis concise and actionable.
"""
        return prompt
    
    def _extract_severity(self, analysis):
        """Extract severity from AI analysis."""
        analysis_lower = analysis.lower()
        if 'high risk' in analysis_lower or 'critical' in analysis_lower:
            return 'high'
        elif 'medium risk' in analysis_lower or 'moderate' in analysis_lower:
            return 'medium'
        else:
            return 'low'
    
    def suggest_test_improvements(self, test_results):
        """Suggest improvements to test coverage using AI."""
        if not self.client:
            return "AI suggestions unavailable (no API key configured)"
        
        try:
            prompt = f"""
Based on these test results, suggest improvements to test coverage:

{json.dumps(test_results, indent=2)}

What additional tests should be added? What areas need more coverage?
"""
            
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a QA expert suggesting test improvements."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.5,
                    max_tokens=800
                )
                return response.choices[0].message.content
            
        except Exception as e:
            return f"AI suggestions failed: {str(e)}"
