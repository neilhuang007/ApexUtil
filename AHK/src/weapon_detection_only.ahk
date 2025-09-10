#NoEnv
#MaxHotkeysPerInterval 99000000
#HotkeyInterval 99000000
#KeyHistory 0
#SingleInstance force
#MaxThreadsBuffer on
#Persistent
Process, Priority, , A
SetBatchLines, -1
ListLines Off
SetWorkingDir %A_ScriptDir%
SetKeyDelay, -1, -1
SetMouseDelay, -1
SetDefaultMouseSpeed, 0
SetWinDelay, -1
SetControlDelay, -1
SendMode Input

; read settings.ini
GoSub, IniRead

; weapon type constants
global DEFAULT_WEAPON_TYPE := "DEFAULT"
global R99_WEAPON_TYPE := "R99"
global R301_WEAPON_TYPE := "R301"
global FLATLINE_WEAPON_TYPE := "FLATLINE"
global SPITFIRE_WEAPON_TYPE := "SPITFIRE"
global LSTAR_WEAPON_TYPE := "LSTAR"
global DEVOTION_WEAPON_TYPE := "DEVOTION"
global DEVOTION_TURBO_WEAPON_TYPE := "DEVOTION TURBO"
global VOLT_WEAPON_TYPE := "VOLT"
global HAVOC_WEAPON_TYPE := "HAVOC"
global HAVOC_TURBO_WEAPON_TYPE := "HAVOC TURBO"
global NEMESIS_WEAPON_TYPE := "NEMESIS"
global NEMESIS_CHARGED_WEAPON_TYPE := "NEMESIS CHARGED"
global PROWLER_WEAPON_TYPE := "PROWLER"
global HEMLOK_WEAPON_TYPE := "HEMLOK"
global HEMLOK_SINGLE_WEAPON_TYPE := "HEMLOK SINGLE"
global RE45_WEAPON_TYPE := "RE45"
global ALTERNATOR_WEAPON_TYPE := "ALTERNATOR"
global P2020_WEAPON_TYPE := "P2020"
global RAMPAGE_WEAPON_TYPE := "RAMPAGE"
global WINGMAN_WEAPON_TYPE := "WINGMAN"
global G7_WEAPON_TYPE := "G7"
global CAR_WEAPON_TYPE := "CAR"
global P3030_WEAPON_TYPE := "3030"
global SHOTGUN_WEAPON_TYPE := "shotgun"
global SNIPER_WEAPON_TYPE := "sniper"
global PEACEKEEPER_WEAPON_TYPE := "peacekeeper"
global SELLA_WEAPON_TYPE := "sella"

; x, y pos for weapon1 and weapon 2
global WEAPON_1_PIXELS := LoadPixel("weapon1")
global WEAPON_2_PIXELS := LoadPixel("weapon2")

; weapon colors
global LIGHT_WEAPON_COLOR := 0x2D547D
global HEAVY_WEAPON_COLOR := 0x596B38
global ENERGY_WEAPON_COLOR := 0x286E5A
global SUPPY_DROP_COLOR_NORMAL := 0x3701B2
global SUPPY_DROP_COLOR_PROTANOPIA := 0x714AB2
global SUPPY_DROP_COLOR_DEUTERANOPIA := 0x1920B2
global SUPPY_DROP_COLOR_TRITANOPIA := 0x312E90
global SUPPY_DROP_COLOR := SUPPY_DROP_COLOR_NORMAL
global colorblind
if (colorblind == "Protanopia") {
    SUPPY_DROP_COLOR := SUPPY_DROP_COLOR_PROTANOPIA
} else if (colorblind == "Deuteranopia") {
    SUPPY_DROP_COLOR := SUPPY_DROP_COLOR_DEUTERANOPIA
} else if (colorblind == "Tritanopia") {
    SUPPY_DROP_COLOR := SUPPY_DROP_COLOR_TRITANOPIA
}
global SHOTGUN_WEAPON_COLOR := 0x07206B
global SNIPER_WEAPON_COLOR := 0x8F404B
global SELLA_WEAPON_COLOR := 0xA13CA1

; weapon pixel patterns - three x, y check points with expected values
global R99_PIXELS := LoadPixel("r99")
global R301_PIXELS := LoadPixel("r301")
global P2020_PIXELS := LoadPixel("p2020")
global RE45_PIXELS := LoadPixel("re45")
global G7_PIXELS := LoadPixel("g7")
global SPITFIRE_PIXELS := LoadPixel("spitfire")
global FLATLINE_PIXELS := LoadPixel("flatline")
global PROWLER_PIXELS := LoadPixel("prowler")
global RAMPAGE_PIXELS := LoadPixel("rampage")
global P3030_PIXELS := LoadPixel("p3030")
global CAR_PIXELS := LoadPixel("car")
global DEVOTION_PIXELS := LoadPixel("devotion")
global HAVOC_PIXELS := LoadPixel("havoc")
global VOLT_PIXELS := LoadPixel("volt")
global NEMESIS_PIXELS := LoadPixel("nemesis")
global WINGMAN_PIXELS := LoadPixel("wingman")
global HEMLOK_PIXELS := LoadPixel("hemlok")
global LSTAR_PIXELS := LoadPixel("lstar")
global HAVOC_TURBOCHARGER_PIXELS := LoadPixel("havoc_turbocharger")
global DEVOTION_TURBOCHARGER_PIXELS := LoadPixel("devotion_turbocharger")
global NEMESIS_FULL_CHARGE_PIXELS := LoadPixel("nemesis_full_charge")
global SINGLE_MODE_PIXELS := LoadPixel("single_mode")
global PEACEKEEPER_PIXELS := LoadPixel("peacekeeper")

; weapon detection state
global current_weapon_type := DEFAULT_WEAPON_TYPE
global current_weapon_num := 0
global is_single_mode := false

; load pixel coordinates from resolution file
LoadPixel(name) {
    global resolution
    IniRead, weapon_pixel_str, %A_ScriptDir%\resolution\%resolution%.ini, pixels, %name%
    weapon_num_pixels := []
    Loop, Parse, weapon_pixel_str, `,
    {
        if StrLen(A_LoopField) == 0 {
            Continue
        }
        weapon_num_pixels.Insert(A_LoopField)
    }
    return weapon_num_pixels
}

; check whether the current weapon matches the weapon pixels
CheckWeapon(weapon_pixels)
{
    target_color := 0xFFFFFF
    i := 1
    loop, 3 {
        PixelGetColor, check_point_color, weapon_pixels[i], weapon_pixels[i + 1]
        if (weapon_pixels[i + 2] != (check_point_color == target_color)) {
            return False
        }
        i := i + 3
    }
    return True
}

CheckTurbocharger(turbocharger_pixels)
{
    target_color := 0xFFFFFF
    PixelGetColor, check_point_color, turbocharger_pixels[1], turbocharger_pixels[2]
    if (check_point_color == target_color) {
        return true
    }
    return false
}

IsNemesisFullCharge()
{
    target_color := 0xD6BD62
    PixelGetColor, check_point_color, NEMESIS_FULL_CHARGE_PIXELS[1], NEMESIS_FULL_CHARGE_PIXELS[2]
    if (check_point_color == target_color) {
        return true
    }
    return false
}

CheckSingleMode()
{
    target_color := 0xFFFFFF
    PixelGetColor, check_point_color, SINGLE_MODE_PIXELS[1], SINGLE_MODE_PIXELS[2]
    if (check_point_color == target_color) {
        return true
    }
    return false
}

Reset()
{
    is_single_mode := false
    current_weapon_type := DEFAULT_WEAPON_TYPE
    check_point_color := 0
    current_weapon_num := 0
}

IsSella()
{
    PixelGetColor, check_weapon2_color, WEAPON_2_PIXELS[1], WEAPON_2_PIXELS[2]
    return check_weapon2_color == SELLA_WEAPON_COLOR
}

SetSella()
{
    current_weapon_type := SELLA_WEAPON_TYPE
    MsgBox, Detected: %current_weapon_type%
}

IsValidWeaponColor(weapon_color)
{
    return weapon_color == LIGHT_WEAPON_COLOR || weapon_color == HEAVY_WEAPON_COLOR || weapon_color == SNIPER_WEAPON_COLOR 
    || weapon_color == ENERGY_WEAPON_COLOR || weapon_color == SUPPY_DROP_COLOR || weapon_color == SHOTGUN_WEAPON_COLOR
}

DetectAndSetWeapon()
{
    Reset()
    
    if IsSella() {
        SetSella()
        return
    }

    is_single_mode := CheckSingleMode()

    ; first check which weapon is active
    PixelGetColor, weapon1_color, WEAPON_1_PIXELS[1], WEAPON_1_PIXELS[2]
    PixelGetColor, weapon2_color, WEAPON_2_PIXELS[1], WEAPON_2_PIXELS[2]
    if (IsValidWeaponColor(weapon1_color)) {
        check_point_color := weapon1_color
        current_weapon_num := 1
    } else if (IsValidWeaponColor(weapon2_color)) {
        check_point_color := weapon2_color
        current_weapon_num := 2
    } else {
        MsgBox, No valid weapon detected
        return
    }

    ; then check the weapon type
    if (check_point_color == LIGHT_WEAPON_COLOR) {
        if (CheckWeapon(R301_PIXELS)) {
            current_weapon_type := R301_WEAPON_TYPE
        } else if (CheckWeapon(R99_PIXELS)) {
            current_weapon_type := R99_WEAPON_TYPE
        } else if (CheckWeapon(P2020_PIXELS)) {
            current_weapon_type := P2020_WEAPON_TYPE
        } else if (CheckWeapon(RE45_PIXELS)) {
            current_weapon_type := RE45_WEAPON_TYPE
        } else if (CheckWeapon(CAR_PIXELS)) { 
            current_weapon_type := CAR_WEAPON_TYPE 
        } else if (CheckWeapon(G7_PIXELS)) {
            current_weapon_type := G7_WEAPON_TYPE
        } else if (CheckWeapon(SPITFIRE_PIXELS)) {
            current_weapon_type := SPITFIRE_WEAPON_TYPE
        }
    } else if (check_point_color == HEAVY_WEAPON_COLOR) {
        if (CheckWeapon(FLATLINE_PIXELS)) {
            current_weapon_type := FLATLINE_WEAPON_TYPE
        } else if (CheckWeapon(PROWLER_PIXELS)) {
            current_weapon_type := PROWLER_WEAPON_TYPE
        } else if (CheckWeapon(RAMPAGE_PIXELS)) {
            current_weapon_type := RAMPAGE_WEAPON_TYPE
        } else if (CheckWeapon(CAR_PIXELS)) { 
            current_weapon_type := CAR_WEAPON_TYPE 
        } else if (CheckWeapon(P3030_PIXELS)) {
            current_weapon_type := P3030_WEAPON_TYPE 
        }
    } else if (check_point_color == ENERGY_WEAPON_COLOR) {
        if (CheckWeapon(VOLT_PIXELS)) {
            current_weapon_type := VOLT_WEAPON_TYPE
        } else if (CheckWeapon(DEVOTION_PIXELS)) {
            current_weapon_type := DEVOTION_WEAPON_TYPE
            if (CheckTurbocharger(DEVOTION_TURBOCHARGER_PIXELS)) {
                current_weapon_type := DEVOTION_TURBO_WEAPON_TYPE
            }
        } else if (CheckWeapon(HAVOC_PIXELS)) {
            current_weapon_type := HAVOC_WEAPON_TYPE
            if (CheckTurbocharger(HAVOC_TURBOCHARGER_PIXELS)) {
                current_weapon_type := HAVOC_TURBO_WEAPON_TYPE
            }
        } else if (CheckWeapon(NEMESIS_PIXELS)) {
            current_weapon_type := NEMESIS_WEAPON_TYPE
            if (IsNemesisFullCharge()) {
                current_weapon_type := NEMESIS_CHARGED_WEAPON_TYPE
            }
        }
    } else if (check_point_color == SUPPY_DROP_COLOR) {
        if (CheckWeapon(HEMLOK_PIXELS)) {
            current_weapon_type := HEMLOK_WEAPON_TYPE
            if (is_single_mode) {
                current_weapon_type := HEMLOK_SINGLE_WEAPON_TYPE
            }
        } else if (CheckWeapon(LSTAR_PIXELS)) {
            current_weapon_type := LSTAR_WEAPON_TYPE
        }
    } else if (check_point_color == SHOTGUN_WEAPON_COLOR) {
        current_weapon_type := SHOTGUN_WEAPON_TYPE
    } else if (check_point_color == SNIPER_WEAPON_COLOR) {
        if (CheckWeapon(WINGMAN_PIXELS)) {
            current_weapon_type := WINGMAN_WEAPON_TYPE
        } else {
            current_weapon_type := SNIPER_WEAPON_TYPE
        }
    }
    
    MsgBox, Detected weapon: %current_weapon_type% in slot %current_weapon_num%
}

; Trigger weapon detection on key presses
~$*E Up::
    Sleep, 300
    DetectAndSetWeapon()
return

~$*B::
    Sleep, 250
    DetectAndSetWeapon()
return

~$*1::
~$*2::
~$*R::
    Sleep, 100
    DetectAndSetWeapon()
return

~$*3::
    Reset()
    MsgBox, Weapon detection reset
return

~$*Z::
    Sleep, 300  
    if IsSella() {
        SetSella()
    } else {
        Reset()
        MsgBox, No Sella weapon detected
    }
return

~End::
ExitApp

IniRead:
    IfNotExist, settings.ini
    {
        MsgBox, Couldn't find settings.ini. I'll create one for you.

        IniWrite, "1920x1080", settings.ini, screen settings, resolution
        IniWrite, "Normal"`n, settings.ini, screen settings, colorblind
        
        if (A_ScriptName == "weapon_detection_only.ahk") {
            Run "weapon_detection_only.ahk"
        }
    }
    Else {
        IniRead, resolution, settings.ini, screen settings, resolution
        IniRead, colorblind, settings.ini, screen settings, colorblind
    }
return