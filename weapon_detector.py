"""
Pixel-based weapon detection for Apex Legends
Based on AHK pixel detection method - supports multiple resolutions
"""

import os
import json
from mss import mss
import pyautogui
from typing import Dict, List, Tuple, Optional

# Weapon type colors (BGR format for cv2, convert to RGB for pyautogui)
WEAPON_COLORS = {
    "LIGHT": 0x2D547D,
    "HEAVY": 0x596B38,
    "ENERGY": 0x286E5A,
    "SNIPER": 0x8F404B,
    "SHOTGUN": 0x07206B,
    "SUPPLY_DROP": 0x3701B2,
    "SUPPLY_DROP_PROTANOPIA": 0x714AB2,
    "SUPPLY_DROP_DEUTERANOPIA": 0x1920B2,
    "SUPPLY_DROP_TRITANOPIA": 0x312E90,
}

# Target color for weapon identification
TARGET_COLOR = 0xFFFFFF

class WeaponDetector:
    def __init__(self, resolution="1920x1080", colorblind_mode="Normal"):
        self.sct = mss()
        self.resolution = resolution
        self.colorblind_mode = colorblind_mode
        self.weapon_configs = {}
        self.weapon1_pos = None
        self.weapon2_pos = None
        
        # Set supply drop color based on colorblind mode
        if colorblind_mode == "Protanopia":
            WEAPON_COLORS["SUPPLY_DROP"] = WEAPON_COLORS["SUPPLY_DROP_PROTANOPIA"]
        elif colorblind_mode == "Deuteranopia":
            WEAPON_COLORS["SUPPLY_DROP"] = WEAPON_COLORS["SUPPLY_DROP_DEUTERANOPIA"]
        elif colorblind_mode == "Tritanopia":
            WEAPON_COLORS["SUPPLY_DROP"] = WEAPON_COLORS["SUPPLY_DROP_TRITANOPIA"]
        
        self.load_resolution_config()
    
    def load_resolution_config(self):
        """Load pixel coordinates for the current resolution"""
        config_file = f"resolutions/{self.resolution}.json"
        
        if not os.path.exists(config_file):
            print(f"Resolution config {config_file} not found")
            self.create_default_config()
            return
        
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        # Load weapon slot positions
        self.weapon1_pos = tuple(config["weapon_slots"]["slot1"])
        self.weapon2_pos = tuple(config["weapon_slots"]["slot2"])
        
        # Load weapon pixel patterns
        self.weapon_configs = config["weapons"]
    
    def create_default_config(self):
        """Create a default configuration file for 1920x1080"""
        os.makedirs("resolutions", exist_ok=True)
        
        default_config = {
            "weapon_slots": {
                "slot1": [1521, 1038],
                "slot2": [1824, 1036]
            },
            "weapons": {
                "R-99": [[1606, 986, 1], [1671, 974, 0], [1641, 1004, 1]],
                "R-301": [[1655, 976, 0], [1683, 968, 1], [1692, 974, 1]],
                "FLATLINE": [[1651, 985, 0], [1575, 980, 1], [1586, 984, 1]],
                "SPITFIRE": [[1693, 972, 1], [1652, 989, 1], [1645, 962, 1]],
                "ALTERNATOR": [[1615, 979, 1], [1642, 980, 1], [1646, 978, 0]],
                "VOLT": [[1644, 981, 0], [1585, 976, 1], [1680, 971, 1]],
                "DEVOTION": [[1700, 971, 1], [1662, 980, 0], [1561, 972, 1]],
                "HAVOC": [[1656, 996, 1], [1658, 985, 0], [1637, 962, 1]],
                "NEMESIS": [[1565, 980, 1], [1670, 995, 0], [1685, 975, 1]],
                "L-STAR": [[1587, 973, 1], [1641, 989, 0], [1667, 969, 1]],
                "HEMLOK": [[1622, 970, 1], [1646, 984, 0], [1683, 974, 1]],
                "PROWLER": [[1607, 991, 1], [1632, 985, 0], [1627, 993, 1]],
                "RAMPAGE": [[1560, 975, 1], [1645, 985, 0], [1695, 983, 1]],
                "CAR": [[1605, 970, 1], [1586, 973, 1], [1605, 971, 1]],
                "RE-45": [[1605, 975, 1], [1638, 980, 0], [1662, 1004, 1]],
                "P2020": [[1609, 970, 1], [1633, 981, 0], [1650, 1004, 1]],
                "WINGMAN": [[1603, 984, 1], [1644, 983, 0], [1657, 1001, 1]],
                "G7": [[1573, 974, 1], [1659, 981, 0], [1703, 989, 1]],
                "30-30": [[1622, 975, 1], [1702, 981, 0], [1676, 988, 0]]
            }
        }
        
        with open(f"resolutions/{self.resolution}.json", 'w') as f:
            json.dump(default_config, f, indent=2)
        
        self.load_resolution_config()
    
    def get_pixel_color(self, x: int, y: int) -> int:
        """Get the color of a pixel at the specified coordinates"""
        # Using pyautogui for pixel color (it's faster for single pixels)
        rgb = pyautogui.pixel(x, y)
        # Convert RGB to hex
        return (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]
    
    def check_weapon_pattern(self, weapon_pixels: List[List[int]]) -> bool:
        """
        Check if the current screen matches the weapon pixel pattern
        Each weapon has 3 check points: [x, y, expected_white]
        expected_white: 1 if pixel should be white (0xFFFFFF), 0 if not
        """
        for pixel_data in weapon_pixels:
            x, y, expected_white = pixel_data
            pixel_color = self.get_pixel_color(x, y)
            
            # Check if pixel is white (allowing some tolerance)
            is_white = self.is_color_match(pixel_color, TARGET_COLOR)
            
            if bool(expected_white) != is_white:
                return False
        
        return True
    
    def is_color_match(self, color1: int, color2: int, tolerance: int = 10) -> bool:
        """Check if two colors match within a tolerance"""
        r1 = (color1 >> 16) & 0xFF
        g1 = (color1 >> 8) & 0xFF
        b1 = color1 & 0xFF
        
        r2 = (color2 >> 16) & 0xFF
        g2 = (color2 >> 8) & 0xFF
        b2 = color2 & 0xFF
        
        return (abs(r1 - r2) <= tolerance and 
                abs(g1 - g2) <= tolerance and 
                abs(b1 - b2) <= tolerance)
    
    def get_weapon_type_color(self, slot: int) -> Optional[str]:
        """Get the weapon type based on the color at weapon slot position"""
        if slot == 1:
            pos = self.weapon1_pos
        else:
            pos = self.weapon2_pos
        
        if not pos:
            return None
        
        color = self.get_pixel_color(pos[0], pos[1])
        
        # Check which weapon type color matches
        for weapon_type, type_color in WEAPON_COLORS.items():
            if self.is_color_match(color, type_color, tolerance=15):
                return weapon_type
        
        return None
    
    def detect_weapon(self, slot: int) -> Optional[str]:
        """
        Detect the weapon in the specified slot (1 or 2)
        Returns the weapon name or None if not detected
        """
        # First get the weapon type color
        weapon_type = self.get_weapon_type_color(slot)
        
        if not weapon_type:
            return None
        
        # Filter weapons by type and check patterns
        weapons_to_check = self.get_weapons_by_type(weapon_type)
        
        for weapon_name in weapons_to_check:
            if weapon_name in self.weapon_configs:
                weapon_pixels = self.weapon_configs[weapon_name]
                if self.check_weapon_pattern(weapon_pixels):
                    return weapon_name
        
        return None
    
    def get_weapons_by_type(self, weapon_type: str) -> List[str]:
        """Get list of weapons that belong to a specific type"""
        # Weapon categorization based on ammo type
        # Note: CAR can use both light and heavy ammo
        weapon_categories = {
            "LIGHT": ["R-99", "R-301", "RE-45", "P2020", "G7", "SPITFIRE", "ALTERNATOR", "CAR"],
            "HEAVY": ["FLATLINE", "PROWLER", "RAMPAGE", "30-30", "CAR"],
            "ENERGY": ["VOLT", "DEVOTION", "HAVOC", "NEMESIS"],
            "SNIPER": ["WINGMAN"],
            "SUPPLY_DROP": ["HEMLOK", "L-STAR"],
            "SHOTGUN": [],  # Not implementing shotguns for now
        }
        
        return weapon_categories.get(weapon_type, [])
    
    def add_custom_resolution(self, width: int, height: int):
        """Helper to add custom resolution configuration"""
        resolution = f"{width}x{height}"
        config_file = f"resolutions/{resolution}.json"
        
        if os.path.exists(config_file):
            print(f"Resolution {resolution} already exists")
            return
        
        # Calculate positions based on resolution ratios (from 1920x1080 base)
        base_width = 1920
        base_height = 1080
        
        width_ratio = width / base_width
        height_ratio = height / base_height
        
        # Load base configuration
        with open("resolutions/1920x1080.json", 'r') as f:
            base_config = json.load(f)
        
        # Scale all coordinates
        new_config = {
            "weapon_slots": {
                "slot1": [int(base_config["weapon_slots"]["slot1"][0] * width_ratio),
                         int(base_config["weapon_slots"]["slot1"][1] * height_ratio)],
                "slot2": [int(base_config["weapon_slots"]["slot2"][0] * width_ratio),
                         int(base_config["weapon_slots"]["slot2"][1] * height_ratio)]
            },
            "weapons": {}
        }
        
        # Scale weapon pixel coordinates
        for weapon, pixels in base_config["weapons"].items():
            new_pixels = []
            for pixel in pixels:
                new_pixels.append([
                    int(pixel[0] * width_ratio),
                    int(pixel[1] * height_ratio),
                    pixel[2]  # Keep the expected value
                ])
            new_config["weapons"][weapon] = new_pixels
        
        # Save new configuration
        os.makedirs("resolutions", exist_ok=True)
        with open(config_file, 'w') as f:
            json.dump(new_config, f, indent=2)
        
        print(f"Created configuration for {resolution}")


if __name__ == "__main__":
    # Test the detector
    detector = WeaponDetector()
    
    print("Weapon Detector initialized")
    print(f"Resolution: {detector.resolution}")
    print(f"Weapon configs loaded: {len(detector.weapon_configs)}")
    
    # You can test detection here
    # weapon = detector.detect_weapon(1)
    # print(f"Detected weapon in slot 1: {weapon}")