"""
Simple weapon detection test - iterates through all images in test directory
Outputs: detected slot and weapon being used
"""

import os
import glob
from PIL import Image
from weapon_detector import WeaponDetector
from unittest.mock import patch


def test_all_images():
    """Test all images and output detected slot and weapon"""
    detector = WeaponDetector(resolution="1920x1080")
    
    # Find all image files in test directory
    image_files = glob.glob("test/*.jpg") + glob.glob("test/*.png")
    
    if not image_files:
        print("No images found in test directory")
        return
    
    print("WEAPON DETECTION RESULTS")
    print("=" * 40)
    
    for image_path in sorted(image_files):
        print(f"Image: {os.path.basename(image_path)}")
        
        try:
            img = Image.open(image_path).convert("RGB")
            
            def mock_get_pixel_color(x, y):
                if x < img.width and y < img.height:
                    rgb = img.getpixel((x, y))
                    return (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]
                return 0x000000
            
            with patch.object(detector, 'get_pixel_color', side_effect=mock_get_pixel_color):
                # Check both slots
                for slot in [1, 2]:
                    detected_weapon = detector.detect_weapon(slot)
                    if detected_weapon:
                        print(f"  Slot {slot}: {detected_weapon}")
                        break
                else:
                    print("  No weapon detected")
        
        except Exception as e:
            print(f"  Error: {e}")
        
        print()


if __name__ == "__main__":
    test_all_images()