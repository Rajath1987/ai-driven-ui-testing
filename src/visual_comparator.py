"""Visual comparison utilities using image processing."""
import os
import io
from PIL import Image, ImageDraw, ImageFont, ImageChops
import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim
from config.config import Config

class VisualComparator:
    """Compares screenshots visually."""
    
    def __init__(self):
        """Initialize the visual comparator."""
        self.threshold = Config.IMAGE_SIMILARITY_THRESHOLD
    
    def capture_screenshot(self, driver, filepath):
        """Capture full page screenshot."""
        try:
            # Get page dimensions
            total_height = driver.execute_script("return document.body.scrollHeight")
            viewport_height = driver.execute_script("return window.innerHeight")
            viewport_width = driver.execute_script("return window.innerWidth")
            
            # Scroll and capture
            screenshots = []
            offset = 0
            
            while offset < total_height:
                driver.execute_script(f"window.scrollTo(0, {offset});")
                driver.implicitly_wait(1)
                
                screenshot = driver.get_screenshot_as_png()
                screenshots.append(Image.open(io.BytesIO(screenshot)))
                
                offset += viewport_height
            
            # Stitch screenshots together
            if len(screenshots) == 1:
                final_image = screenshots[0]
            else:
                final_image = Image.new('RGB', (viewport_width, total_height))
                y_offset = 0
                for img in screenshots:
                    final_image.paste(img, (0, y_offset))
                    y_offset += img.size[1]
            
            # Save screenshot
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            final_image.save(filepath)
            print(f"Screenshot saved: {filepath}")
            return filepath
        
        except Exception as e:
            # Fallback to simple screenshot
            driver.save_screenshot(filepath)
            print(f"Simple screenshot saved: {filepath}")
            return filepath
    
    def simple_capture(self, driver, filepath):
        """Capture simple screenshot without scrolling."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        driver.save_screenshot(filepath)
        return filepath
    
    def compare_images(self, image1_path, image2_path, diff_path=None):
        """Compare two images and return similarity score."""
        try:
            # Load images
            img1 = cv2.imread(image1_path)
            img2 = cv2.imread(image2_path)
            
            if img1 is None or img2 is None:
                return {'similarity': 0.0, 'error': 'Could not load images'}
            
            # Resize images to same dimensions
            height = max(img1.shape[0], img2.shape[0])
            width = max(img1.shape[1], img2.shape[1])
            
            img1_resized = cv2.resize(img1, (width, height))
            img2_resized = cv2.resize(img2, (width, height))
            
            # Convert to grayscale
            gray1 = cv2.cvtColor(img1_resized, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(img2_resized, cv2.COLOR_BGR2GRAY)
            
            # Calculate SSIM
            similarity_score, diff = ssim(gray1, gray2, full=True)
            
            # Create difference image
            if diff_path:
                diff = (diff * 255).astype("uint8")
                
                # Threshold the difference image
                thresh = cv2.threshold(diff, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
                
                # Find contours
                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                # Draw rectangles around differences
                result_img = img2_resized.copy()
                for contour in contours:
                    x, y, w, h = cv2.boundingRect(contour)
                    if w * h > 100:  # Filter small differences
                        cv2.rectangle(result_img, (x, y), (x + w, y + h), (0, 0, 255), 2)
                
                os.makedirs(os.path.dirname(diff_path), exist_ok=True)
                cv2.imwrite(diff_path, result_img)
            
            return {
                'similarity': float(similarity_score),
                'passed': similarity_score >= self.threshold,
                'threshold': self.threshold,
                'diff_path': diff_path if diff_path else None
            }
        
        except Exception as e:
            return {'similarity': 0.0, 'error': str(e)}
    
    def get_image_hash(self, image_path):
        """Get perceptual hash of an image."""
        try:
            img = Image.open(image_path)
            img = img.resize((8, 8), Image.LANCZOS).convert('L')
            pixels = list(img.getdata())
            avg = sum(pixels) / len(pixels)
            return ''.join('1' if p > avg else '0' for p in pixels)
        except Exception as e:
            return None
