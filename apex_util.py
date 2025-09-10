from pynput.keyboard import Key, Controller
import time
import os

keyboard = Controller()

def load_config(config_file='weapons_config.txt'):
    """Load weapon configuration from text file with format: KEY WEAPON_NAME"""
    weapon_config = {}
    
    if not os.path.exists(config_file):
        print(f"Config file '{config_file}' not found, creating empty config")
        with open(config_file, 'w') as f:
            f.write("# Weapon Configuration\n")
            f.write("# Format: KEY WEAPON_NAME\n")
            f.write("# Example: F1 R-301\n")
        return weapon_config
    
    with open(config_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                parts = line.split(None, 1)
                if len(parts) == 2:
                    key, weapon = parts
                    weapon_config[weapon.upper()] = key.upper()
    
    return weapon_config

def get_key_mapping(key_string):
    key_string = key_string.lower().strip()
    
    special_keys = {
        'f1': Key.f1,
        'f2': Key.f2,
        'f3': Key.f3,
        'f4': Key.f4,
        'f5': Key.f5,
        'f6': Key.f6,
        'f7': Key.f7,
        'f8': Key.f8,
        'f9': Key.f9,
        'f10': Key.f10,
        'f11': Key.f11,
        'f12': Key.f12,
        'tab': Key.tab,
        'caps_lock': Key.caps_lock,
        'shift': Key.shift,
        'ctrl': Key.ctrl,
        'alt': Key.alt,
        'space': Key.space,
        'enter': Key.enter,
        'esc': Key.esc,
        'backspace': Key.backspace,
        'delete': Key.delete,
        'up': Key.up,
        'down': Key.down,
        'left': Key.left,
        'right': Key.right,
    }
    
    if key_string in special_keys:
        return special_keys[key_string]
    elif len(key_string) == 1:
        return key_string
    else:
        return None

def presskey(weapon_name, weapon_config=None):
    """Press key associated with weapon name from config"""
    if weapon_config is None:
        weapon_config = load_config()
    
    weapon_name_upper = weapon_name.upper()
    
    if weapon_name_upper not in weapon_config:
        return False
    
    key_string = weapon_config[weapon_name_upper]
    key_to_press = get_key_mapping(key_string.lower())
    
    if key_to_press is None:
        return False
    
    keyboard.press(key_to_press)
    time.sleep(0.05)
    keyboard.release(key_to_press)
    
    print(f"[KEY PRESS] {key_string} for {weapon_name}")
    return True

if __name__ == "__main__":
    print("Apex Legends Weapon Key Press Utility")
    print("--------------------------------------")
    
    try:
        config = load_config()
        if 'weapons' in config:
            print("Available weapons:")
            for weapon in config['weapons']:
                print(f"  - {weapon}: {config['weapons'][weapon]}")
        
        print("\nTesting with example weapons...")
        presskey("r301")
        time.sleep(1)
        presskey("wingman")
        
    except FileNotFoundError:
        print("No config file found. Please create 'weapons_config.txt' with weapon mappings.")