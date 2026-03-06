# -*- coding: utf-8 -*-
import time
import os
import sys
import io
import ctypes
from pywinauto import Application, Desktop
from PIL import ImageGrab

# Force UTF-8 stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

EXE_PATH = r"C:\Users\Ernesto\Desktop\Ананас\ToolDrive\bin\Release\net8.0-windows\ToolDrive.exe"
WORK_DIR = r"C:\Users\Ernesto\Desktop\Ананас\ToolDrive\bin\Release\net8.0-windows"
SDIR = r"C:\Users\Ernesto\Desktop\Ананас\screenshots"
PASSWORD = "123123"

class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

user32 = ctypes.windll.user32

def capture(hwnd, name):
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    img = ImageGrab.grab(bbox=(rect.left+1, rect.top+1, rect.right-1, rect.bottom-1))
    path = os.path.join(SDIR, name)
    img.save(path, "PNG")
    print(f"  Saved {name} ({img.size[0]}x{img.size[1]})")

def find_btn(win, substr):
    substr_l = substr.lower()
    for btn in win.descendants(control_type="Button"):
        if substr_l in btn.window_text().lower():
            return btn
    return None

# Kill old instances
os.system('taskkill /f /im ToolDrive.exe 2>nul')
time.sleep(2)

# Start
print("Starting app...")
app = Application(backend='uia').start(EXE_PATH, work_dir=WORK_DIR)
time.sleep(5)

login_win = app.top_window()
print(f"Login: '{login_win.window_text()}'")

# Clean login screenshot
capture(login_win.handle, "login.png")

# Enter creds
edits = login_win.descendants(control_type="Edit")
edits[0].click_input()
edits[0].type_keys("^a")
time.sleep(0.2)
edits[0].type_keys("admin", with_spaces=True)
time.sleep(0.3)

if len(edits) >= 2:
    edits[1].click_input()
    time.sleep(0.2)
    edits[1].type_keys(PASSWORD, with_spaces=True)
time.sleep(0.5)

# Click login
login_btn = find_btn(login_win, "\u0432\u043e\u0439\u0442\u0438")
if login_btn:
    print(f"  Clicking: '{login_btn.window_text()}'")
    login_btn.click_input()
else:
    login_win.type_keys("{ENTER}")
time.sleep(5)

# Find main window
main_win = None
for win in Desktop(backend='uia').windows():
    title = win.window_text()
    r = RECT()
    user32.GetWindowRect(win.handle, ctypes.byref(r))
    w = r.right - r.left
    if w > 800:
        main_win = win
        print(f"Main window: '{title}' ({w}x{r.bottom-r.top})")
        break

if not main_win:
    main_win = app.top_window()
    print(f"Fallback main: '{main_win.window_text()}'")

hwnd = main_win.handle
time.sleep(2)

# Debug: print all buttons with repr
print("\n=== ALL BUTTONS ===")
for i, btn in enumerate(main_win.descendants(control_type="Button")):
    txt = btn.window_text()
    r = btn.rectangle()
    print(f"  [{i}] '{txt}' repr={repr(txt)} x={r.left} y={r.top}")

# Equipment page (default after login)
print("\n--- Equipment page ---")
capture(hwnd, "equipment.png")

# Navigate via sidebar buttons
nav_items = [
    ("\u043a\u043b\u0438\u0435\u043d\u0442", "clients.png"),       # клиент
    ("\u0430\u0440\u0435\u043d\u0434", "rentals.png"),        # аренд
    ("\u043e\u0442\u0447\u0435\u0442", "reports.png"),        # отчет
    ("\u043e\u0442\u0447\u0451\u0442", "reports.png"),        # отчёт
    ("\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b", "users.png"),  # пользовател
]

captured = set()
for substr, fname in nav_items:
    if fname in captured:
        continue
    btn = find_btn(main_win, substr)
    if btn:
        print(f"\n--- {fname} (btn='{btn.window_text()}') ---")
        btn.click_input()
        time.sleep(2.5)
        capture(hwnd, fname)
        captured.add(fname)

# If some pages missing, try by index - sidebar buttons are typically first N buttons
if len(captured) < 4:
    print("\n=== Trying navigation by button position ===")
    all_btns = main_win.descendants(control_type="Button")
    # Sidebar buttons are typically on the left side (x < 260)
    sidebar_btns = []
    for btn in all_btns:
        r = btn.rectangle()
        if r.left < 300 and btn.window_text().strip():
            sidebar_btns.append(btn)
            print(f"  Sidebar btn: '{btn.window_text()}' x={r.left} y={r.top}")

    # The sidebar buttons should be in order: Техника, Клиенты, Аренда, Отчёты, Пользователи
    page_map = {
        1: "clients.png",
        2: "rentals.png",
        3: "reports.png",
        4: "users.png",
    }

    for idx, fname in page_map.items():
        if fname not in captured and idx < len(sidebar_btns):
            btn = sidebar_btns[idx]
            print(f"\n--- {fname} by index [{idx}] btn='{btn.window_text()}' ---")
            btn.click_input()
            time.sleep(2.5)
            capture(hwnd, fname)
            captured.add(fname)

print(f"\nDone! Captured {len(captured) + 1} screenshots (login + {len(captured)} pages)")
