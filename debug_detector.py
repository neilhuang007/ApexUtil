"""
Debug utility for weapon detection
Helps visualize pixel positions and validate detection accuracy
"""

import pyautogui
import keyboard
import time
from weapon_detector import WeaponDetector
from PIL import Image, ImageDraw, ImageFont
import os
import json


class DetectorDebugger:
    """Debug tool for weapon detection system"""
    
    def __init__(self, resolution="1920x1080"):
        self.detector = WeaponDetector(resolution=resolution)
        self.resolution = resolution
        self.debug_mode = True
        
    def capture_and_analyze(self, slot=1):
        """Capture screen and analyze weapon detection"""
        print(f"\n{'='*60}")
        print(f"ANALYZING WEAPON SLOT {slot}")
        print(f"{'='*60}")
        
        # Get weapon slot position
        if slot == 1:
            pos = self.detector.weapon1_pos
        else:
            pos = self.detector.weapon2_pos
        
        print(f"Weapon slot position: {pos}")
        
        # Get color at weapon slot
        slot_color = self.detector.get_pixel_color(pos[0], pos[1])
        print(f"Slot color: {hex(slot_color)}")
        
        # Identify weapon type
        weapon_type = self.detector.get_weapon_type_color(slot)
        print(f"Detected weapon type: {weapon_type}")
        
        if not weapon_type:
            print("No weapon type detected!")
            return None
        
        # Get weapons to check
        weapons_to_check = self.detector.get_weapons_by_type(weapon_type)
        print(f"Checking weapons: {weapons_to_check}")
        
        # Check each weapon pattern
        print("\nPattern matching results:")
        print("-" * 40)
        
        detected_weapon = None
        for weapon_name in weapons_to_check:
            if weapon_name in self.detector.weapon_configs:
                weapon_pixels = self.detector.weapon_configs[weapon_name]
                print(f"\n{weapon_name}:")
                
                match = True
                for i, pixel_data in enumerate(weapon_pixels):
                    x, y, expected_white = pixel_data
                    pixel_color = self.detector.get_pixel_color(x, y)
                    is_white = self.detector.is_color_match(pixel_color, 0xFFFFFF)
                    
                    matches = bool(expected_white) == is_white
                    status = "✓" if matches else "✗"
                    
                    print(f"  Point {i+1}: ({x}, {y})")
                    print(f"    Color: {hex(pixel_color)}")
                    print(f"    Expected white: {bool(expected_white)}, Is white: {is_white}")
                    print(f"    Result: {status}")
                    
                    if not matches:
                        match = False
                
                if match:
                    detected_weapon = weapon_name
                    print(f"  MATCH FOUND: {weapon_name}")
                    break
        
        print(f"\n{'='*60}")
        print(f"FINAL RESULT: {detected_weapon if detected_weapon else 'No weapon detected'}")
        print(f"{'='*60}")
        
        return detected_weapon
    
    def create_debug_screenshot(self, filename="debug_screenshot.png"):
        """Create annotated screenshot showing detection points"""
        print(f"\nCreating debug screenshot: {filename}")
        
        # Take screenshot
        screenshot = pyautogui.screenshot()
        img = Image.new('RGB', screenshot.size)
        img.paste(screenshot)
        draw = ImageDraw.Draw(img)
        
        # Draw weapon slot positions
        for slot in [1, 2]:
            if slot == 1:
                pos = self.detector.weapon1_pos
                color = (255, 0, 0)  # Red for slot 1
            else:
                pos = self.detector.weapon2_pos
                color = (0, 255, 0)  # Green for slot 2
            
            if pos:
                # Draw crosshair at slot position
                x, y = pos
                draw.line([x-10, y, x+10, y], fill=color, width=2)
                draw.line([x, y-10, x, y+10], fill=color, width=2)
                draw.text((x+15, y-10), f"Slot {slot}", fill=color)
        
        # Draw all weapon detection points
        colors = [(255, 255, 0), (255, 0, 255), (0, 255, 255)]  # Different colors for each point
        
        for weapon_name, pixel_patterns in self.detector.weapon_configs.items():
            for i, pattern in enumerate(pixel_patterns):
                x, y, expected = pattern
                color = colors[i % len(colors)]
                
                # Draw small rectangle at detection point
                draw.rectangle([x-1, y-1, x+1, y+1], fill=color)
        
        img.save(filename)
        print(f"Debug screenshot saved: {filename}")
        return img
    
    def continuous_monitor(self):
        """Continuously monitor weapon detection"""
        print("\n" + "="*60)
        print("CONTINUOUS WEAPON MONITORING")
        print("Press 'Q' to quit, '1' or '2' to check slots")
        print("="*60 + "\n")
        
        last_weapon_slot1 = None
        last_weapon_slot2 = None
        
        try:
            while True:
                if keyboard.is_pressed('q'):
                    print("\nExiting monitor mode...")
                    break
                
                if keyboard.is_pressed('1'):
                    weapon = self.detector.detect_weapon(1)
                    if weapon != last_weapon_slot1:
                        print(f"[SLOT 1] Weapon changed: {last_weapon_slot1} -> {weapon}")
                        last_weapon_slot1 = weapon
                    time.sleep(0.2)
                
                if keyboard.is_pressed('2'):
                    weapon = self.detector.detect_weapon(2)
                    if weapon != last_weapon_slot2:
                        print(f"[SLOT 2] Weapon changed: {last_weapon_slot2} -> {weapon}")
                        last_weapon_slot2 = weapon
                    time.sleep(0.2)
                
                time.sleep(0.01)
        
        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
    
    def validate_config_coordinates(self):
        """Validate that all coordinates are within screen bounds"""
        width, height = pyautogui.size()
        print(f"\nValidating coordinates for {self.resolution} (Screen: {width}x{height})")
        print("="*60)
        
        issues = []
        
        # Check weapon slot positions
        for slot_name, pos in [("slot1", self.detector.weapon1_pos), 
                               ("slot2", self.detector.weapon2_pos)]:
            if pos:
                x, y = pos
                if x >= width or y >= height:
                    issues.append(f"Weapon {slot_name} position ({x}, {y}) is out of bounds")
        
        # Check weapon patterns
        for weapon_name, patterns in self.detector.weapon_configs.items():
            for i, pattern in enumerate(patterns):
                x, y, _ = pattern
                if x >= width or y >= height:
                    issues.append(f"{weapon_name} point {i+1} ({x}, {y}) is out of bounds")
        
        if issues:
            print("ISSUES FOUND:")
            for issue in issues:
                print(f"  ✗ {issue}")
        else:
            print("✓ All coordinates are valid!")
        
        return len(issues) == 0
    
    def export_detection_data(self, slot=1):
        """Export detection data for analysis"""
        data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "resolution": self.resolution,
            "slot": slot,
            "detection_results": {}
        }
        
        # Get weapon type
        weapon_type = self.detector.get_weapon_type_color(slot)
        data["weapon_type"] = weapon_type
        
        if weapon_type:
            weapons = self.detector.get_weapons_by_type(weapon_type)
            for weapon in weapons:
                if weapon in self.detector.weapon_configs:
                    patterns = self.detector.weapon_configs[weapon]
                    weapon_data = []
                    
                    for pattern in patterns:
                        x, y, expected = pattern
                        color = self.detector.get_pixel_color(x, y)
                        weapon_data.append({
                            "position": [x, y],
                            "expected_white": bool(expected),
                            "actual_color": hex(color),
                            "is_white": self.detector.is_color_match(color, 0xFFFFFF)
                        })
                    
                    data["detection_results"][weapon] = weapon_data
        
        # Save to file
        filename = f"debug_export_{slot}_{time.strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Detection data exported to: {filename}")
        return data


def main():
    """Main debug interface"""
    print("="*60)
    print("APEX WEAPON DETECTOR - DEBUG MODE")
    print("="*60)
    
    # Get current resolution
    width, height = pyautogui.size()
    resolution = f"{width}x{height}"
    print(f"Current resolution: {resolution}")
    
    debugger = DetectorDebugger(resolution=resolution)
    
    while True:
        print("\n" + "-"*40)
        print("DEBUG MENU:")
        print("1. Analyze weapon slot 1")
        print("2. Analyze weapon slot 2")
        print("3. Create debug screenshot")
        print("4. Continuous monitoring")
        print("5. Validate configuration")
        print("6. Export detection data")
        print("7. Run quick test")
        print("Q. Quit")
        print("-"*40)
        
        choice = input("Select option: ").strip().lower()
        
        if choice == '1':
            debugger.capture_and_analyze(1)
        elif choice == '2':
            debugger.capture_and_analyze(2)
        elif choice == '3':
            debugger.create_debug_screenshot()
        elif choice == '4':
            debugger.continuous_monitor()
        elif choice == '5':
            debugger.validate_config_coordinates()
        elif choice == '6':
            slot = input("Which slot (1/2)? ").strip()
            if slot in ['1', '2']:
                debugger.export_detection_data(int(slot))
        elif choice == '7':
            print("\nRunning quick test...")
            print("Press 1 or 2 to test weapon detection")
            print("Results will appear here. Press ESC to stop.")
            
            while not keyboard.is_pressed('esc'):
                if keyboard.is_pressed('1'):
                    result = debugger.detector.detect_weapon(1)
                    print(f"Slot 1: {result}")
                    time.sleep(0.3)
                elif keyboard.is_pressed('2'):
                    result = debugger.detector.detect_weapon(2)
                    print(f"Slot 2: {result}")
                    time.sleep(0.3)
                time.sleep(0.01)
        elif choice == 'q':
            break
        else:
            print("Invalid option!")
    
    print("\nDebug session ended.")


if __name__ == "__main__":
    main()