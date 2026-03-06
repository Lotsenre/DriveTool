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
SDIR = r"C:\Users\Ernesto\Desktop\Ананас\screenshots"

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

# Connect to running ToolDrive
print("Connecting to ToolDrive...")
main_win = None
for win in Desktop(backend='uia').windows():
    title = win.window_text()
    r = RECT()
    user32.GetWindowRect(win.handle, ctypes.byref(r))
    h = r.bottom - r.top
    if 'ToolDrive' in title and h > 400:
        main_win = win
        print(f"  Found: '{title}' ({r.right-r.left}x{h})")
        break

if not main_win:
    print("Not found, please make sure ToolDrive is running and logged in!")
    sys.exit(1)

hwnd = main_win.handle

# Sidebar buttons are at indices 5-9 with empty text
# They are ordered: ТЕХНИКА, КЛИЕНТЫ, АРЕНДА, ОТЧЁТЫ, ПОЛЬЗОВАТЕЛИ
all_btns = main_win.descendants(control_type="Button")
sidebar_btns = []
for btn in all_btns:
    r = btn.rectangle()
    # Sidebar buttons: x around 340, between y=250 and y=500
    if r.left < 400 and 200 < r.top < 500 and (r.right - r.left) > 200:
        sidebar_btns.append(btn)
        print(f"  Sidebar btn: text='{btn.window_text()}' y={r.top}")

sidebar_btns.sort(key=lambda b: b.rectangle().top)
print(f"  Found {len(sidebar_btns)} sidebar buttons")

# 0=Техника (already active), 1=Клиенты, 2=Аренда, 3=Отчёты, 4=Пользователи
pages = [
    (0, "equipment.png"),
    (1, "clients.png"),
    (2, "rentals.png"),
    (3, "reports.png"),
    (4, "users.png"),
]

for idx, fname in pages:
    if idx < len(sidebar_btns):
        btn = sidebar_btns[idx]
        print(f"\n--- {fname} (btn index={idx}, y={btn.rectangle().top}) ---")
        btn.click_input()
        time.sleep(2.5)
        capture(hwnd, fname)
    else:
        print(f"  Skipping {fname}: button index {idx} out of range")

print(f"\nDone! All screenshots in {SDIR}")
