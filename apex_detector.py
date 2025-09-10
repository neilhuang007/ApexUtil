"""
Apex Legends Weapon Detection System
Combined GUI and detection engine with automatic key pressing
"""

import tkinter as tk
from tkinter import ttk, font, messagebox
import threading
import time
import os
import json
import pyautogui
import keyboard
from typing import Dict, List, Tuple, Optional
from pynput.keyboard import Key, Controller
from mss import mss
from PIL import Image, ImageDraw


# Disable pyautogui failsafe
pyautogui.FAILSAFE = False

# Weapon type colors (including variants from different game states/skins)
WEAPON_COLORS = {
    "LIGHT": 0x2D547D,
    "LIGHT_ALT": 0x7e542e,  # Alternative light weapon color (from test image)
    "HEAVY": 0x596B38,
    "ENERGY": 0x286E5A,
    "SNIPER": 0x8F404B,
    "SHOTGUN": 0x07206B,
    "SUPPLY_DROP": 0x3701B2,
}

TARGET_COLOR = 0xFFFFFF


class WeaponDetector:
    """Core weapon detection engine"""
    
    def __init__(self, resolution="1920x1080"):
        self.sct = mss()
        self.resolution = resolution
        self.weapon_configs = {}
        self.weapon1_pos = None
        self.weapon2_pos = None
        self.load_resolution_config()
    
    def load_resolution_config(self):
        """Load pixel coordinates for the current resolution"""
        config_file = f"resolutions/{self.resolution}.json"
        
        if not os.path.exists(config_file):
            self.create_default_config()
            return
        
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        self.weapon1_pos = tuple(config["weapon_slots"]["slot1"])
        self.weapon2_pos = tuple(config["weapon_slots"]["slot2"])
        self.weapon_configs = config["weapons"]
    
    def create_default_config(self):
        """Create a default configuration file"""
        os.makedirs("resolutions", exist_ok=True)
        
        # Scale coordinates if not 1920x1080
        width, height = map(int, self.resolution.split('x'))
        width_ratio = width / 1920
        height_ratio = height / 1080
        
        default_config = {
            "weapon_slots": {
                "slot1": [int(1521 * width_ratio), int(1038 * height_ratio)],
                "slot2": [int(1824 * width_ratio), int(1036 * height_ratio)]
            },
            "weapons": {
                "R-99": [[int(1606 * width_ratio), int(986 * height_ratio), 1], 
                        [int(1671 * width_ratio), int(974 * height_ratio), 0], 
                        [int(1641 * width_ratio), int(1004 * height_ratio), 1]],
                "R-301": [[int(1655 * width_ratio), int(976 * height_ratio), 0], 
                         [int(1683 * width_ratio), int(968 * height_ratio), 1], 
                         [int(1692 * width_ratio), int(974 * height_ratio), 1]],
                "FLATLINE": [[int(1651 * width_ratio), int(985 * height_ratio), 0], 
                            [int(1575 * width_ratio), int(980 * height_ratio), 1], 
                            [int(1586 * width_ratio), int(984 * height_ratio), 1]],
                "VOLT": [[int(1644 * width_ratio), int(981 * height_ratio), 0], 
                        [int(1585 * width_ratio), int(976 * height_ratio), 1], 
                        [int(1680 * width_ratio), int(971 * height_ratio), 1]],
                "DEVOTION": [[int(1700 * width_ratio), int(971 * height_ratio), 1], 
                            [int(1662 * width_ratio), int(980 * height_ratio), 0], 
                            [int(1561 * width_ratio), int(972 * height_ratio), 1]],
                "HAVOC": [[int(1656 * width_ratio), int(996 * height_ratio), 1], 
                         [int(1658 * width_ratio), int(985 * height_ratio), 0], 
                         [int(1637 * width_ratio), int(962 * height_ratio), 1]],
                "NEMESIS": [[int(1565 * width_ratio), int(980 * height_ratio), 1], 
                           [int(1670 * width_ratio), int(995 * height_ratio), 0], 
                           [int(1685 * width_ratio), int(975 * height_ratio), 1]],
                "L-STAR": [[int(1587 * width_ratio), int(973 * height_ratio), 1], 
                          [int(1641 * width_ratio), int(989 * height_ratio), 0], 
                          [int(1667 * width_ratio), int(969 * height_ratio), 1]],
                "HEMLOK": [[int(1622 * width_ratio), int(970 * height_ratio), 1], 
                          [int(1646 * width_ratio), int(984 * height_ratio), 0], 
                          [int(1683 * width_ratio), int(974 * height_ratio), 1]],
                "SPITFIRE": [[int(1693 * width_ratio), int(972 * height_ratio), 1], 
                            [int(1652 * width_ratio), int(989 * height_ratio), 1], 
                            [int(1645 * width_ratio), int(962 * height_ratio), 1]],
                "ALTERNATOR": [[int(1615 * width_ratio), int(979 * height_ratio), 1], 
                              [int(1642 * width_ratio), int(980 * height_ratio), 1], 
                              [int(1646 * width_ratio), int(978 * height_ratio), 0]],
                "CAR": [[int(1605 * width_ratio), int(970 * height_ratio), 1], 
                       [int(1586 * width_ratio), int(973 * height_ratio), 1], 
                       [int(1605 * width_ratio), int(971 * height_ratio), 1]],
                "RAMPAGE": [[int(1560 * width_ratio), int(975 * height_ratio), 1], 
                           [int(1645 * width_ratio), int(985 * height_ratio), 0], 
                           [int(1695 * width_ratio), int(983 * height_ratio), 1]],
                "PROWLER": [[int(1607 * width_ratio), int(991 * height_ratio), 1], 
                           [int(1632 * width_ratio), int(985 * height_ratio), 0], 
                           [int(1627 * width_ratio), int(993 * height_ratio), 1]],
                "WINGMAN": [[int(1603 * width_ratio), int(984 * height_ratio), 1], 
                           [int(1644 * width_ratio), int(983 * height_ratio), 0], 
                           [int(1657 * width_ratio), int(1001 * height_ratio), 1]]
            }
        }
        
        with open(f"resolutions/{self.resolution}.json", 'w') as f:
            json.dump(default_config, f, indent=2)
        
        self.load_resolution_config()
    
    def get_pixel_color(self, x: int, y: int) -> int:
        """Get the color of a pixel at the specified coordinates"""
        rgb = pyautogui.pixel(x, y)
        return (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]
    
    def is_color_match(self, color1: int, color2: int, tolerance: int = 15) -> bool:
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
    
    def check_weapon_pattern(self, weapon_pixels: List[List[int]]) -> bool:
        """Check if the current screen matches the weapon pixel pattern"""
        for pixel_data in weapon_pixels:
            x, y, expected_white = pixel_data
            pixel_color = self.get_pixel_color(x, y)
            is_white = self.is_color_match(pixel_color, TARGET_COLOR, tolerance=10)
            
            if bool(expected_white) != is_white:
                return False
        
        return True
    
    def get_weapon_type_color(self, slot: int) -> Optional[str]:
        """Get the weapon type based on the color at weapon slot position"""
        pos = self.weapon1_pos if slot == 1 else self.weapon2_pos
        if not pos:
            return None
        
        color = self.get_pixel_color(pos[0], pos[1])
        
        for weapon_type, type_color in WEAPON_COLORS.items():
            if self.is_color_match(color, type_color, tolerance=15):
                return weapon_type
        
        return None
    
    def get_weapons_by_type(self, weapon_type: str) -> List[str]:
        """Get list of weapons that belong to a specific type"""
        weapon_categories = {
            "LIGHT": ["R-99", "R-301", "SPITFIRE", "ALTERNATOR", "CAR"],
            "LIGHT_ALT": ["R-99", "R-301", "SPITFIRE", "ALTERNATOR", "CAR"],  # Same as LIGHT
            "HEAVY": ["FLATLINE", "PROWLER", "RAMPAGE", "CAR"],
            "ENERGY": ["VOLT", "DEVOTION", "HAVOC", "NEMESIS"],
            "SNIPER": ["WINGMAN"],
            "SUPPLY_DROP": ["HEMLOK", "L-STAR"],
            "SHOTGUN": [],
        }
        
        return weapon_categories.get(weapon_type, [])
    
    def detect_active_slot(self) -> Optional[int]:
        """Automatically detect which weapon slot is currently active (AHK-style)"""
        # Check both slots to see which has a valid weapon color
        slot1_type = self.get_weapon_type_color(1)
        slot2_type = self.get_weapon_type_color(2)
        
        # If we don't get a recognized type, check if there's any significant color
        if not slot1_type:
            slot1_color = self.get_pixel_color(self.weapon1_pos[0], self.weapon1_pos[1]) if self.weapon1_pos else 0
            if slot1_color > 0x200000:  # Has significant color brightness
                slot1_type = "UNKNOWN"
        
        if not slot2_type:
            slot2_color = self.get_pixel_color(self.weapon2_pos[0], self.weapon2_pos[1]) if self.weapon2_pos else 0
            if slot2_color > 0x200000:  # Has significant color brightness
                slot2_type = "UNKNOWN"
        
        # Priority: Slot 1 first, then Slot 2 (same as AHK logic)
        if slot1_type:
            return 1
        elif slot2_type:
            return 2
        else:
            return None
    
    def detect_weapon(self, slot: int) -> Optional[str]:
        """Detect the weapon in the specified slot"""
        weapon_type = self.get_weapon_type_color(slot)
        
        if not weapon_type:
            return None
        
        weapons_to_check = self.get_weapons_by_type(weapon_type)
        
        for weapon_name in weapons_to_check:
            if weapon_name in self.weapon_configs:
                weapon_pixels = self.weapon_configs[weapon_name]
                if self.check_weapon_pattern(weapon_pixels):
                    return weapon_name
        
        return None
    
    def detect_current_weapon(self) -> Tuple[Optional[int], Optional[str]]:
        """Detect current active slot and weapon (AHK-style automatic detection)"""
        active_slot = self.detect_active_slot()
        if active_slot:
            weapon = self.detect_weapon(active_slot)
            return active_slot, weapon
        return None, None


class KeyPresser:
    """Handles key pressing functionality"""
    
    def __init__(self):
        self.keyboard_controller = Controller()
        self.weapon_config = {}
        self.load_config()
    
    def load_config(self, config_file='weapons_config.txt'):
        """Load weapon configuration from text file"""
        self.weapon_config = {}
        
        if not os.path.exists(config_file):
            self.create_default_config(config_file)
            return
        
        with open(config_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split(None, 1)
                    if len(parts) == 2:
                        key, weapon = parts
                        self.weapon_config[weapon.upper()] = key.upper()
    
    def create_default_config(self, config_file):
        """Create default weapon configuration"""
        with open(config_file, 'w') as f:
            f.write("# Weapon Configuration\n")
            f.write("# Format: KEY WEAPON_NAME\n\n")
            f.write("F1 R-301\n")
            f.write("F2 R-99\n")
            f.write("F3 VOLT\n")
            f.write("F4 FLATLINE\n")
            f.write("F5 CAR\n")
            f.write("F6 HEMLOK\n")
            f.write("F7 NEMESIS\n")
            f.write("F8 ALTERNATOR\n")
            f.write("F9 HAVOC\n")
            f.write("F10 DEVOTION\n")
            f.write("F11 SPITFIRE\n")
            f.write("F12 L-STAR\n")
        
        self.load_config(config_file)
    
    def get_key_mapping(self, key_string):
        """Get the actual key object from string"""
        key_string = key_string.lower().strip()
        
        special_keys = {
            'f1': Key.f1, 'f2': Key.f2, 'f3': Key.f3, 'f4': Key.f4,
            'f5': Key.f5, 'f6': Key.f6, 'f7': Key.f7, 'f8': Key.f8,
            'f9': Key.f9, 'f10': Key.f10, 'f11': Key.f11, 'f12': Key.f12,
            'tab': Key.tab, 'space': Key.space, 'enter': Key.enter,
            'shift': Key.shift, 'ctrl': Key.ctrl, 'alt': Key.alt,
        }
        
        if key_string in special_keys:
            return special_keys[key_string]
        elif len(key_string) == 1:
            return key_string
        else:
            return None
    
    def press_key(self, weapon_name):
        """Press key associated with weapon name"""
        weapon_name_upper = weapon_name.upper()
        
        if weapon_name_upper not in self.weapon_config:
            return False, "No key configured"
        
        key_string = self.weapon_config[weapon_name_upper]
        key_to_press = self.get_key_mapping(key_string.lower())
        
        if key_to_press is None:
            return False, "Invalid key"
        
        try:
            self.keyboard_controller.press(key_to_press)
            time.sleep(0.05)
            self.keyboard_controller.release(key_to_press)
            return True, f"Pressed {key_string}"
        except Exception as e:
            return False, f"Error: {str(e)}"


class ApexDetectorGUI:
    """Main GUI application"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Apex Legends Weapon Detection")
        self.root.geometry("500x400")
        self.root.configure(bg='#1a1a1a')
        
        # Initialize detection system
        resolution = f"{pyautogui.size()[0]}x{pyautogui.size()[1]}"
        self.detector = WeaponDetector(resolution=resolution)
        self.key_presser = KeyPresser()
        
        # State variables
        self.current_slot = 1
        self.auto_detected_slot = None
        self.current_weapon = None
        self.last_pressed_weapon = None
        self.detection_enabled = False
        self.auto_detection_mode = True  # Auto-detect active slot
        self.detection_thread = None
        self.running = False
        
        self.setup_ui()
        self.start_detection_thread()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_font = font.Font(family="Arial", size=18, weight="bold")
        title_label = tk.Label(
            self.root, 
            text="APEX WEAPON DETECTION", 
            font=title_font,
            fg='#00ff00',
            bg='#1a1a1a'
        )
        title_label.pack(pady=15)
        
        # Resolution info
        resolution = f"{pyautogui.size()[0]}x{pyautogui.size()[1]}"
        tk.Label(
            self.root,
            text=f"Resolution: {resolution}",
            font=("Arial", 9),
            fg='#888888',
            bg='#1a1a1a'
        ).pack()
        
        # Main frame
        main_frame = tk.Frame(self.root, bg='#1a1a1a')
        main_frame.pack(expand=True, fill='both', padx=20, pady=10)
        
        # Status frame
        status_frame = tk.Frame(main_frame, bg='#2d2d2d', relief='raised', bd=2)
        status_frame.pack(fill='x', pady=5)
        
        # Detection toggle
        button_row1 = tk.Frame(status_frame, bg='#2d2d2d')
        button_row1.pack(pady=10)
        
        self.toggle_button = tk.Button(
            button_row1,
            text="START DETECTION",
            command=self.toggle_detection,
            bg='#006600',
            fg='#ffffff',
            font=("Arial", 11, "bold"),
            width=15
        )
        self.toggle_button.pack(side='left', padx=5)
        
        # Auto detection toggle
        self.auto_button = tk.Button(
            button_row1,
            text="AUTO SLOT: ON",
            command=self.toggle_auto_mode,
            bg='#0066cc',
            fg='#ffffff',
            font=("Arial", 11, "bold"),
            width=15
        )
        self.auto_button.pack(side='left', padx=5)
        
        # Current slot display
        slot_frame = tk.Frame(main_frame, bg='#2d2d2d', relief='raised', bd=2)
        slot_frame.pack(fill='x', pady=5)
        
        tk.Label(
            slot_frame, 
            text="WEAPON SLOT", 
            font=("Arial", 11, "bold"),
            fg='#cccccc',
            bg='#2d2d2d'
        ).pack(pady=5)
        
        # Slot status display
        self.slot_status_label = tk.Label(
            slot_frame,
            text="Manual: Slot 1",
            font=("Arial", 10),
            fg='#888888',
            bg='#2d2d2d'
        )
        self.slot_status_label.pack()
        
        # Slot buttons
        slot_button_frame = tk.Frame(slot_frame, bg='#2d2d2d')
        slot_button_frame.pack(pady=5)
        
        self.slot1_button = tk.Button(
            slot_button_frame,
            text="SLOT 1",
            command=lambda: self.set_slot(1),
            bg='#006600',
            fg='#ffffff',
            font=("Arial", 10, "bold"),
            width=10
        )
        self.slot1_button.pack(side='left', padx=5)
        
        self.slot2_button = tk.Button(
            slot_button_frame,
            text="SLOT 2",
            command=lambda: self.set_slot(2),
            bg='#444444',
            fg='#ffffff',
            font=("Arial", 10, "bold"),
            width=10
        )
        self.slot2_button.pack(side='left', padx=5)
        
        # Weapon display
        weapon_frame = tk.Frame(main_frame, bg='#2d2d2d', relief='raised', bd=2)
        weapon_frame.pack(fill='x', pady=5)
        
        tk.Label(
            weapon_frame, 
            text="DETECTED WEAPON", 
            font=("Arial", 11, "bold"),
            fg='#cccccc',
            bg='#2d2d2d'
        ).pack(pady=5)
        
        self.weapon_label = tk.Label(
            weapon_frame,
            text="None",
            font=("Arial", 20, "bold"),
            fg='#888888',
            bg='#2d2d2d'
        )
        self.weapon_label.pack(pady=10)
        
        # Key display
        key_frame = tk.Frame(main_frame, bg='#2d2d2d', relief='raised', bd=2)
        key_frame.pack(fill='x', pady=5)
        
        tk.Label(
            key_frame, 
            text="KEY TO PRESS", 
            font=("Arial", 11, "bold"),
            fg='#cccccc',
            bg='#2d2d2d'
        ).pack(pady=5)
        
        self.key_label = tk.Label(
            key_frame,
            text="None",
            font=("Arial", 18, "bold"),
            fg='#888888',
            bg='#2d2d2d'
        )
        self.key_label.pack(pady=10)
        
        # Status bar
        self.status_label = tk.Label(
            self.root,
            text="Ready - Click START DETECTION to begin",
            font=("Arial", 10),
            fg='#cccccc',
            bg='#1a1a1a'
        )
        self.status_label.pack(side='bottom', pady=10)
    
    def toggle_auto_mode(self):
        """Toggle between auto and manual slot detection"""
        self.auto_detection_mode = not self.auto_detection_mode
        
        if self.auto_detection_mode:
            self.auto_button.config(text="AUTO SLOT: ON", bg='#0066cc')
            self.slot_status_label.config(text="Auto: Detecting...")
            # Hide manual slot buttons when in auto mode
            self.slot1_button.config(state='disabled')
            self.slot2_button.config(state='disabled')
        else:
            self.auto_button.config(text="AUTO SLOT: OFF", bg='#666666')
            self.slot_status_label.config(text=f"Manual: Slot {self.current_slot}")
            # Show manual slot buttons
            self.slot1_button.config(state='normal')
            self.slot2_button.config(state='normal')
    
    def set_slot(self, slot):
        """Set current weapon slot (manual mode only)"""
        if self.auto_detection_mode:
            return  # Don't allow manual setting in auto mode
            
        self.current_slot = slot
        self.slot_status_label.config(text=f"Manual: Slot {slot}")
        
        # Update button colors
        if slot == 1:
            self.slot1_button.config(bg='#006600')
            self.slot2_button.config(bg='#444444')
        else:
            self.slot1_button.config(bg='#444444')
            self.slot2_button.config(bg='#006600')
    
    def toggle_detection(self):
        """Toggle detection on/off"""
        self.detection_enabled = not self.detection_enabled
        
        if self.detection_enabled:
            self.toggle_button.config(text="STOP DETECTION", bg='#cc0000')
            self.status_label.config(text="Detection ACTIVE - Switch slots to detect weapons")
        else:
            self.toggle_button.config(text="START DETECTION", bg='#006600')
            self.status_label.config(text="Detection STOPPED")
            self.clear_display()
    
    def clear_display(self):
        """Clear weapon and key display"""
        self.current_weapon = None
        self.weapon_label.config(text="None", fg='#888888')
        self.key_label.config(text="None", fg='#888888')
    
    def update_display(self, weapon_name, key_name=None, status_msg=""):
        """Update the display with detection results"""
        if weapon_name:
            self.weapon_label.config(text=weapon_name, fg='#00ff00')
            
            if key_name:
                self.key_label.config(text=key_name, fg='#00ff00')
            else:
                self.key_label.config(text="Not Configured", fg='#ff6600')
        else:
            self.weapon_label.config(text="None", fg='#888888')
            self.key_label.config(text="None", fg='#888888')
        
        if status_msg:
            self.status_label.config(text=status_msg)
    
    def detect_and_press(self):
        """Detect weapon and press key if needed"""
        if not self.detection_enabled:
            return
        
        try:
            # Use automatic or manual slot detection
            if self.auto_detection_mode:
                active_slot, detected_weapon = self.detector.detect_current_weapon()
                
                if active_slot != self.auto_detected_slot:
                    self.auto_detected_slot = active_slot
                    if active_slot:
                        self.slot_status_label.config(text=f"Auto: Slot {active_slot}")
                    else:
                        self.slot_status_label.config(text="Auto: No weapon")
                
                current_slot = active_slot
            else:
                detected_weapon = self.detector.detect_weapon(self.current_slot)
                current_slot = self.current_slot
            
            if detected_weapon != self.current_weapon:
                self.current_weapon = detected_weapon
                
                if detected_weapon and current_slot:
                    # Get key mapping
                    weapon_upper = detected_weapon.upper()
                    if weapon_upper in self.key_presser.weapon_config:
                        key_name = self.key_presser.weapon_config[weapon_upper]
                        
                        # Press key if different weapon detected
                        if detected_weapon != self.last_pressed_weapon:
                            success, message = self.key_presser.press_key(detected_weapon)
                            if success:
                                self.last_pressed_weapon = detected_weapon
                                mode = "AUTO" if self.auto_detection_mode else "MANUAL"
                                status_msg = f"[{mode} SLOT {current_slot}] {detected_weapon} -> {key_name}"
                            else:
                                status_msg = f"[ERROR] {message}"
                        else:
                            mode = "AUTO" if self.auto_detection_mode else "MANUAL"
                            status_msg = f"[{mode} SLOT {current_slot}] {detected_weapon} (already active)"
                        
                        self.update_display(detected_weapon, key_name, status_msg)
                    else:
                        mode = "AUTO" if self.auto_detection_mode else "MANUAL"
                        self.update_display(detected_weapon, None, 
                                          f"[{mode} SLOT {current_slot}] {detected_weapon} (no key configured)")
                else:
                    mode = "AUTO" if self.auto_detection_mode else "MANUAL"
                    slot_display = current_slot if current_slot else "None"
                    self.update_display(None, None, f"[{mode}] No weapon detected (Slot {slot_display})")
                    
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}")
    
    def detection_loop(self):
        """Background detection loop"""
        last_slot = self.current_slot
        last_auto_slot = None
        
        while self.running:
            try:
                if self.detection_enabled:
                    if self.auto_detection_mode:
                        # In auto mode, continuously detect
                        self.detect_and_press()
                    else:
                        # In manual mode, only detect when slot changes
                        if self.current_slot != last_slot:
                            last_slot = self.current_slot
                            self.last_pressed_weapon = None  # Reset when switching slots
                            self.detect_and_press()
                
                time.sleep(0.1)  # Check every 100ms
                
            except Exception as e:
                print(f"Detection loop error: {e}")
                time.sleep(1)
    
    def start_detection_thread(self):
        """Start the background detection thread"""
        self.running = True
        self.detection_thread = threading.Thread(target=self.detection_loop, daemon=True)
        self.detection_thread.start()
    
    def on_closing(self):
        """Handle window closing"""
        self.running = False
        if self.detection_thread:
            self.detection_thread.join(timeout=1)
        self.root.destroy()
    
    def run(self):
        """Run the application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Show startup message
        messagebox.showinfo(
            "Apex Weapon Detection",
            "Welcome to Apex Weapon Detection!\n\n"
            "Instructions:\n"
            "1. Click START DETECTION\n"
            "2. Click SLOT 1 or SLOT 2 to switch weapons\n"
            "3. Keys will be pressed automatically when weapons are detected\n\n"
            "Configure keys in weapons_config.txt"
        )
        
        self.root.mainloop()


def main():
    """Main function"""
    try:
        app = ApexDetectorGUI()
        app.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()