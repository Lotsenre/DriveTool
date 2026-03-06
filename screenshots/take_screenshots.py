import time
import os
import ctypes
from pywinauto import Application, Desktop
from PIL import ImageGrab

EXE_PATH = r"C:\Users\Ernesto\Desktop\Ананас\ToolDrive\bin\Release\net8.0-windows\ToolDrive.exe"
WORK_DIR = r"C:\Users\Ernesto\Desktop\Ананас\ToolDrive\bin\Release\net8.0-windows"
SCREENSHOTS_DIR = r"C:\Users\Ernesto\Desktop\Ананас\screenshots"

class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

user32 = ctypes.windll.user32

def capture_window(hwnd, filepath):
    """Capture a screenshot of a specific window."""
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    # Add small margin to avoid window border artifacts
    img = ImageGrab.grab(bbox=(rect.left + 1, rect.top + 1, rect.right - 1, rect.bottom - 1))
    img.save(filepath, "PNG")
    print(f"  Saved: {os.path.basename(filepath)} ({img.size[0]}x{img.size[1]})")
    return img.size

def find_button_by_text(win, partial_text):
    """Find a button by partial text match (case-insensitive)."""
    buttons = win.descendants(control_type="Button")
    partial_lower = partial_text.lower()
    for btn in buttons:
        txt = btn.window_text().lower()
        if partial_lower in txt:
            return btn
    return None

def find_buttons_with_text(win):
    """List all buttons with their text for debugging."""
    buttons = win.descendants(control_type="Button")
    result = []
    for btn in buttons:
        txt = btn.window_text()
        if txt.strip():
            result.append(txt)
    return result

try:
    # 1. Start the app
    print("Starting ToolDrive...")
    app = Application(backend='uia').start(EXE_PATH, work_dir=WORK_DIR)
    time.sleep(4)

    # 2. Find the login window
    print("Looking for login window...")
    login_win = None
    for win in Desktop(backend='uia').windows():
        title = win.window_text().lower()
        if 'tooldrive' in title or 'login' in title or 'вход' in title or 'авториз' in title:
            login_win = win
            break

    if not login_win:
        # Try to connect by process
        login_win = app.top_window()

    print(f"  Found window: '{login_win.window_text()}'")

    # 3. Take login screenshot (empty)
    time.sleep(1)
    hwnd = login_win.handle
    capture_window(hwnd, os.path.join(SCREENSHOTS_DIR, "login.png"))

    # 4. Enter credentials
    print("Entering credentials...")
    edits = login_win.descendants(control_type="Edit")
    print(f"  Found {len(edits)} Edit controls")

    # Find login field
    if len(edits) >= 1:
        edits[0].click_input()
        time.sleep(0.3)
        edits[0].type_keys("admin", with_spaces=True)
        time.sleep(0.3)

    # Find password field (PasswordBox appears as Edit in UIA)
    password_boxes = login_win.descendants(control_type="Edit")
    if len(password_boxes) >= 2:
        password_boxes[1].click_input()
        time.sleep(0.3)
        password_boxes[1].type_keys("Admin123!", with_spaces=True)
        time.sleep(0.3)

    # 5. Click login button
    print("Clicking login button...")
    all_btns = find_buttons_with_text(login_win)
    print(f"  Available buttons: {all_btns}")

    login_btn = find_button_by_text(login_win, "войти")
    if not login_btn:
        login_btn = find_button_by_text(login_win, "login")
    if not login_btn:
        login_btn = find_button_by_text(login_win, "вход")
    if not login_btn:
        # Try any button that's not a link or toggle
        for b in login_win.descendants(control_type="Button"):
            t = b.window_text().strip().lower()
            if t and t not in ['', 'x', '-', 'register', 'регистр']:
                login_btn = b
                break

    if login_btn:
        print(f"  Clicking: '{login_btn.window_text()}'")
        login_btn.click_input()
    else:
        print("  WARNING: Login button not found!")

    time.sleep(4)

    # 6. Find main window
    print("Looking for main window...")
    main_win = None
    for win in Desktop(backend='uia').windows():
        title = win.window_text().lower()
        if 'tooldrive' in title or 'main' in title or 'главн' in title:
            rect = RECT()
            user32.GetWindowRect(win.handle, ctypes.byref(rect))
            width = rect.right - rect.left
            if width > 800:  # Main window should be larger than login
                main_win = win
                break

    if not main_win:
        try:
            main_win = app.top_window()
        except Exception:
            pass

    if not main_win:
        print("  ERROR: Main window not found!")
        print("  Listing all windows:")
        for win in Desktop(backend='uia').windows():
            print(f"    '{win.window_text()}' handle={win.handle}")
    else:
        print(f"  Found: '{main_win.window_text()}'")
        hwnd = main_win.handle
        time.sleep(2)

        # 7. Take screenshots of each page
        # First: Equipment page (should be default)
        capture_window(hwnd, os.path.join(SCREENSHOTS_DIR, "equipment.png"))

        # Navigate to each page via sidebar buttons
        all_main_btns = find_buttons_with_text(main_win)
        print(f"  Main window buttons: {all_main_btns}")

        pages = [
            ("клиент", "clients.png"),
            ("аренд", "rentals.png"),
            ("отчет", "reports.png"),
            ("пользовател", "users.png"),
        ]

        for search_text, filename in pages:
            btn = find_button_by_text(main_win, search_text)
            if btn:
                print(f"  Navigating to '{btn.window_text()}'...")
                btn.click_input()
                time.sleep(2)
                capture_window(hwnd, os.path.join(SCREENSHOTS_DIR, filename))
            else:
                print(f"  WARNING: Button for '{search_text}' not found!")

    print("\nDone! Screenshots saved to:", SCREENSHOTS_DIR)

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    # Don't kill the app - let user close it
    pass
