# -*- coding: utf-8 -*-
import time
import os
import sys
import io
import ctypes
from pywinauto import Application, Desktop
from PIL import ImageGrab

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

# Kill old
os.system('taskkill /f /im ToolDrive.exe 2>nul')
time.sleep(2)

# Start
print("Starting app...")
app = Application(backend='uia').start(EXE_PATH, work_dir=WORK_DIR)
time.sleep(5)

login_win = app.top_window()
print(f"Login: '{login_win.window_text()}'")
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

login_btn = find_btn(login_win, "\u0432\u043e\u0439\u0442\u0438")
if login_btn:
    login_btn.click_input()
else:
    login_win.type_keys("{ENTER}")
time.sleep(5)

# Connect to the main window by title
print("Connecting to main window...")
main_win = None

# Method 1: search Desktop windows by title containing "ToolDrive" but NOT the taskbar
for win in Desktop(backend='uia').windows():
    title = win.window_text()
    r = RECT()
    user32.GetWindowRect(win.handle, ctypes.byref(r))
    w = r.right - r.left
    h = r.bottom - r.top
    # ToolDrive main window should be ~1280x780, NOT the taskbar
    if 'ToolDrive' in title and h > 400:
        main_win = win
        print(f"  Found: '{title}' ({w}x{h})")
        break

# Method 2: try connecting by title regex
if not main_win:
    try:
        app2 = Application(backend='uia').connect(title='ToolDrive', timeout=5)
        main_win = app2.top_window()
        r = RECT()
        user32.GetWindowRect(main_win.handle, ctypes.byref(r))
        print(f"  Connected: '{main_win.window_text()}' ({r.right-r.left}x{r.bottom-r.top})")
    except Exception as e:
        print(f"  Connect failed: {e}")

# Method 3: try the app object directly
if not main_win:
    windows = app.windows()
    for w in windows:
        title = w.window_text()
        r = RECT()
        user32.GetWindowRect(w.handle, ctypes.byref(r))
        h = r.bottom - r.top
        print(f"  App window: '{title}' h={h}")
        if h > 400:
            main_win = w
            break

if not main_win:
    print("FATAL: Cannot find main window!")
    sys.exit(1)

hwnd = main_win.handle
time.sleep(2)

# Debug all buttons
print("\n=== BUTTONS ===")
for i, btn in enumerate(main_win.descendants(control_type="Button")):
    txt = btn.window_text()
    r = btn.rectangle()
    print(f"  [{i}] '{txt}' x={r.left} y={r.top} w={r.right-r.left}")

# Equipment page (default)
print("\n--- equipment.png ---")
capture(hwnd, "equipment.png")

# Navigate sidebar
nav = [
    ("\u043a\u043b\u0438\u0435\u043d\u0442", "clients.png"),
    ("\u0430\u0440\u0435\u043d\u0434", "rentals.png"),
    ("\u043e\u0442\u0447", "reports.png"),
    ("\u043f\u043e\u043b\u044c\u0437", "users.png"),
]

captured = set()
for substr, fname in nav:
    if fname in captured:
        continue
    btn = find_btn(main_win, substr)
    if btn:
        print(f"\n--- {fname} ('{btn.window_text()}') ---")
        btn.click_input()
        time.sleep(2.5)
        capture(hwnd, fname)
        captured.add(fname)
    else:
        print(f"  NOT FOUND: '{substr}'")

# Fallback: sidebar buttons by X position
if len(captured) < 4:
    print("\n=== Sidebar fallback by position ===")
    sidebar_btns = []
    for btn in main_win.descendants(control_type="Button"):
        r = btn.rectangle()
        # Sidebar is 260px wide on left
        if r.left < 350 and r.top > 200 and btn.window_text().strip():
            sidebar_btns.append((r.top, btn))
    sidebar_btns.sort(key=lambda x: x[0])

    for top_y, btn in sidebar_btns:
        print(f"  Sidebar: '{btn.window_text()}' y={top_y}")

    # Order: Техника(0), Клиенты(1), Аренда(2), Отчёты(3), Пользователи(4)
    fallback_map = {1: "clients.png", 2: "rentals.png", 3: "reports.png", 4: "users.png"}
    for idx, fname in fallback_map.items():
        if fname not in captured and idx < len(sidebar_btns):
            _, btn = sidebar_btns[idx]
            print(f"\n--- {fname} by position [{idx}] '{btn.window_text()}' ---")
            btn.click_input()
            time.sleep(2.5)
            capture(hwnd, fname)
            captured.add(fname)

print(f"\nTotal: login + {len(captured) + 1} pages captured")
