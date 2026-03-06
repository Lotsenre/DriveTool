import time
import os
import ctypes
from pywinauto import Application, Desktop
from PIL import ImageGrab

EXE_PATH = r"C:\Users\Ernesto\Desktop\Ананас\ToolDrive\bin\Release\net8.0-windows\ToolDrive.exe"
WORK_DIR = r"C:\Users\Ernesto\Desktop\Ананас\ToolDrive\bin\Release\net8.0-windows"
SCREENSHOTS_DIR = r"C:\Users\Ernesto\Desktop\Ананас\screenshots"
PASSWORD = "123123"

class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

user32 = ctypes.windll.user32

def capture_window(hwnd, filepath):
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    img = ImageGrab.grab(bbox=(rect.left + 1, rect.top + 1, rect.right - 1, rect.bottom - 1))
    img.save(filepath, "PNG")
    print(f"  Saved: {os.path.basename(filepath)} ({img.size[0]}x{img.size[1]})")
    return img.size

def find_button_partial(win, text_lower):
    for btn in win.descendants(control_type="Button"):
        if text_lower in btn.window_text().lower():
            return btn
    return None

try:
    # Kill any existing ToolDrive
    os.system('taskkill /f /im ToolDrive.exe 2>nul')
    time.sleep(2)

    # Start app
    print("Starting ToolDrive...")
    app = Application(backend='uia').start(EXE_PATH, work_dir=WORK_DIR)
    time.sleep(5)

    # Find login window
    login_win = app.top_window()
    print(f"Login window: '{login_win.window_text()}'")

    # Take clean login screenshot first
    capture_window(login_win.handle, os.path.join(SCREENSHOTS_DIR, "login.png"))

    # Enter credentials
    edits = login_win.descendants(control_type="Edit")
    print(f"  Found {len(edits)} edit fields")

    # Clear and type login
    edits[0].click_input()
    edits[0].type_keys("^a")
    time.sleep(0.2)
    edits[0].type_keys("admin", with_spaces=True)
    time.sleep(0.3)

    # Password - find PasswordBox or second edit
    if len(edits) >= 2:
        edits[1].click_input()
        time.sleep(0.2)
        edits[1].type_keys(PASSWORD, with_spaces=True)
    else:
        # Try to find password box differently
        pboxes = login_win.descendants(control_type="Edit")
        if len(pboxes) >= 2:
            pboxes[1].click_input()
            time.sleep(0.2)
            pboxes[1].type_keys(PASSWORD, with_spaces=True)

    time.sleep(0.5)

    # Click ВОЙТИ
    login_btn = find_button_partial(login_win, "войти")
    if not login_btn:
        login_btn = find_button_partial(login_win, "вход")
    if login_btn:
        print(f"  Clicking '{login_btn.window_text()}'")
        login_btn.click_input()
    else:
        print("  Login button not found, trying Enter key")
        login_win.type_keys("{ENTER}")

    time.sleep(5)

    # Find the main window (should be larger than login)
    print("Looking for main window...")
    main_win = None
    for win in Desktop(backend='uia').windows():
        title = win.window_text()
        rect = RECT()
        user32.GetWindowRect(win.handle, ctypes.byref(rect))
        w = rect.right - rect.left
        h = rect.bottom - rect.top
        if w > 800 and ('tooldrive' in title.lower() or 'tool' in title.lower()):
            main_win = win
            print(f"  Found: '{title}' ({w}x{h})")
            break

    if not main_win:
        # Try top window from app
        try:
            main_win = app.top_window()
            rect = RECT()
            user32.GetWindowRect(main_win.handle, ctypes.byref(rect))
            w = rect.right - rect.left
            print(f"  Top window: '{main_win.window_text()}' width={w}")
            if w < 800:
                print("  ERROR: Still on login window. Password might be wrong.")
                # Take screenshot to see what happened
                capture_window(main_win.handle, os.path.join(SCREENSHOTS_DIR, "login_error.png"))
                raise Exception("Login failed - still on login window")
        except Exception as e:
            print(f"  Error: {e}")
            raise

    hwnd = main_win.handle
    time.sleep(2)

    # Take equipment page screenshot (default page)
    capture_window(hwnd, os.path.join(SCREENSHOTS_DIR, "equipment.png"))

    # List all buttons to find navigation
    print("  All buttons in main window:")
    for btn in main_win.descendants(control_type="Button"):
        txt = btn.window_text().strip()
        if txt:
            print(f"    - '{txt}'")

    # Navigate and screenshot each page
    pages = [
        ("клиент", "clients.png"),
        ("аренд", "rentals.png"),
        ("отчет", "reports.png"),
        ("отчёт", "reports.png"),  # with yo
        ("пользовател", "users.png"),
    ]

    captured = set()
    for search_text, filename in pages:
        if filename in captured:
            continue
        btn = find_button_partial(main_win, search_text)
        if btn:
            print(f"  Navigating to '{btn.window_text()}'...")
            btn.click_input()
            time.sleep(2)
            capture_window(hwnd, os.path.join(SCREENSHOTS_DIR, filename))
            captured.add(filename)
        else:
            print(f"  Button '{search_text}' not found")

    print("\nAll done!")

except Exception as e:
    print(f"FATAL ERROR: {e}")
    import traceback
    traceback.print_exc()
