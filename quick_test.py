"""
Quick test of the automatic slot detection feature
"""

from apex_detector import WeaponDetector
import pyautogui

def test_auto_detection():
    print("Testing Automatic Slot Detection")
    print("="*40)
    
    # Get current resolution
    resolution = f"{pyautogui.size()[0]}x{pyautogui.size()[1]}"
    print(f"Resolution: {resolution}")
    
    # Create detector
    detector = WeaponDetector(resolution=resolution)
    
    # Test automatic detection
    print("\nTesting automatic slot detection...")
    active_slot = detector.detect_active_slot()
    print(f"Active slot: {active_slot}")
    
    if active_slot:
        weapon = detector.detect_weapon(active_slot)
        print(f"Weapon in slot {active_slot}: {weapon}")
        
        # Test the combined function
        slot, weapon = detector.detect_current_weapon()
        print(f"Combined detection: Slot {slot}, Weapon {weapon}")
    else:
        print("No active weapon slot detected")
    
    print("\n" + "="*40)
    print("Test completed!")

if __name__ == "__main__":
    test_auto_detection()