"""Configuration management for the testing framework."""
import os
from dotenv import load_dotenv

# Load environment variables from config directory
config_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(config_dir, '.env')
load_dotenv(env_path)

class Config:
    """Configuration class for test parameters."""
    
    # URLs
    PREPROD_URL = os.getenv('PREPROD_URL', 'https://preprod.example.com')
    PROD_URL = os.getenv('PROD_URL', 'https://prod.example.com')
    
    # AI API Keys
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
    
    # Browser Settings
    BROWSER = os.getenv('BROWSER', 'chrome')
    HEADLESS = os.getenv('HEADLESS', 'True').lower() == 'true'
    IMPLICIT_WAIT = int(os.getenv('IMPLICIT_WAIT', '10'))
    
    # Comparison Thresholds
    IMAGE_SIMILARITY_THRESHOLD = float(os.getenv('IMAGE_SIMILARITY_THRESHOLD', '0.95'))
    PERFORMANCE_THRESHOLD_MS = int(os.getenv('PERFORMANCE_THRESHOLD_MS', '2000'))
    
    # Directories
    SCREENSHOTS_DIR = 'screenshots'
    REPORTS_DIR = 'reports'
    LOGS_DIR = 'logs'
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist."""
        for directory in [cls.SCREENSHOTS_DIR, cls.REPORTS_DIR, cls.LOGS_DIR]:
            os.makedirs(directory, exist_ok=True)
            os.makedirs(os.path.join(directory, 'preprod'), exist_ok=True)
            os.makedirs(os.path.join(directory, 'prod'), exist_ok=True)
            os.makedirs(os.path.join(directory, 'diff'), exist_ok=True)
