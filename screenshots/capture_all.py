# -*- coding: utf-8 -*-
"""ToolDrive — Automated Screenshot Capture via pywinauto (UIA backend)."""
import subprocess, time, os, sys, ctypes, io

# Fix encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from pywinauto import Application, Desktop
from pywinauto.keyboard import send_keys
from pywinauto.findwindows import find_windows
from PIL import ImageGrab

# ============================================================
# CONFIG
# ============================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE_PATH = os.path.join(BASE_DIR, "ToolDrive", "bin", "Release", "net8.0-windows", "ToolDrive.exe")
WORK_DIR = os.path.join(BASE_DIR, "ToolDrive", "bin", "Release", "net8.0-windows")
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")
PROCESS_NAME = "ToolDrive"

APP_LOAD_TIMEOUT = 6
LOGIN_WAIT = 4
NAV_WAIT = 2.5
DIALOG_WAIT = 1.5

LOGIN_USER = "admin"
LOGIN_PASS = "Admin123!"

# ============================================================
# HELPERS
# ============================================================
user32 = ctypes.windll.user32

class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


def screenshot_window(hwnd, filename, pad=1):
    """Capture a window by hwnd and save as PNG."""
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.5)
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    img = ImageGrab.grab(bbox=(rect.left + pad, rect.top + pad,
                               rect.right - pad, rect.bottom - pad))
    path = os.path.join(SCREENSHOTS_DIR, filename)
    img.save(path, "PNG")
    size_kb = os.path.getsize(path) / 1024
    print(f"  [OK] {filename} ({size_kb:.0f} KB)")
    return path


def screenshot_win(win, filename):
    """Capture a pywinauto WindowSpecification."""
    return screenshot_window(win.handle, filename)


def kill_app():
    os.system(f"taskkill /F /IM {PROCESS_NAME}.exe >nul 2>&1")
    time.sleep(1)


def find_app_dialog(app, main_hwnd):
    """Find a dialog window belonging to our app (not the main window)."""
    time.sleep(DIALOG_WAIT)
    try:
        top = app.top_window()
        if top.handle != main_hwnd:
            return top
    except Exception:
        pass
    # Fallback: scan desktop
    for w in Desktop(backend='uia').windows():
        try:
            if w.handle == main_hwnd:
                continue
            r = w.rectangle()
            if r.height() < 100 or r.width() < 100:
                continue
            title = w.window_text()
            if not title or title in ('', 'Program Manager'):
                continue
            # Check process
            _, pid = ctypes.windll.user32.GetWindowThreadProcessId(w.handle, ctypes.byref(ctypes.c_ulong()))
            return w
        except Exception:
            continue
    return None


def find_nav_buttons(main_win):
    """Find sidebar navigation buttons by looking for Button controls."""
    all_buttons = main_win.descendants(control_type="Button")
    nav_btns = []
    for btn in all_buttons:
        try:
            r = btn.rectangle()
            # Sidebar buttons are in the left 260px column, roughly y > 100
            if r.left < 300 and r.width() > 150 and r.height() > 30 and r.top > 100 and r.top < 600:
                nav_btns.append(btn)
        except Exception:
            continue
    # Sort by vertical position
    nav_btns.sort(key=lambda b: b.rectangle().top)
    return nav_btns


def find_button_by_text(win, text_candidates):
    """Find a button by partial text match."""
    buttons = win.descendants(control_type="Button")
    text_candidates = [c.lower() for c in text_candidates]
    for btn in buttons:
        try:
            txt = btn.window_text().strip().lower()
            for c in text_candidates:
                if c in txt or txt in c:
                    return btn
        except Exception:
            continue
    return None


def find_tab_items(win):
    """Find TabItem controls."""
    tabs = win.descendants(control_type="TabItem")
    return tabs


def close_dialog_safe(dialog):
    """Safely close a dialog window."""
    if dialog is None:
        return
    try:
        cancel = find_button_by_text(dialog, ["отмена", "cancel", "нет", "no"])
        if cancel:
            cancel.click_input()
            time.sleep(0.5)
            return
    except Exception:
        pass
    try:
        send_keys("%{F4}")
        time.sleep(0.5)
    except Exception:
        pass


# ============================================================
# MAIN CAPTURE FLOW
# ============================================================
def main():
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    kill_app()

    print("=== ToolDrive Screenshot Capture ===")
    print(f"EXE: {EXE_PATH}")
    print(f"Output: {SCREENSHOTS_DIR}")
    print()

    # --- 1. LAUNCH APP ---
    print("[1/8] Launching app...")
    app = Application(backend="uia").start(EXE_PATH, work_dir=WORK_DIR)
    time.sleep(APP_LOAD_TIMEOUT)

    # --- 2. LOGIN WINDOW SCREENSHOTS ---
    print("[2/8] Login window screenshots...")
    login_win = app.top_window()
    login_hwnd = login_win.handle
    login_win.set_focus()
    time.sleep(0.5)

    # 2a. Empty login form
    screenshot_win(login_win, "01_login_empty.png")

    # 2b. Login error (wrong password)
    edits = login_win.descendants(control_type="Edit")
    if len(edits) >= 1:
        edits[0].click_input()
        edits[0].type_keys(LOGIN_USER, with_spaces=True)
    # Find password box
    pw_edits = login_win.descendants(control_type="Edit")
    # PasswordBox in WPF UIA is still "Edit" with IsPassword
    # Try all edits — second one or the one that's a PasswordBox
    if len(pw_edits) >= 2:
        pw_edits[1].click_input()
        pw_edits[1].type_keys("wrongpass", with_spaces=True)
    else:
        # Only one edit visible — password might be special
        send_keys("{TAB}")
        send_keys("wrongpass")

    # Click ВОЙТИ
    login_btn = find_button_by_text(login_win, ["войти"])
    if login_btn:
        login_btn.click_input()
    else:
        send_keys("{ENTER}")
    time.sleep(2)

    screenshot_win(login_win, "02_login_error.png")

    # 2c. Go to register window
    print("[3/8] Register window...")
    # Click "ЗАРЕГИСТРИРОВАТЬСЯ" link — it's a TextBlock, not a button
    # Try clicking by coordinates: bottom of login form, center
    login_rect = login_win.rectangle()
    # The register link is at the bottom of the form
    # Window is 420x560, link is near y=500
    reg_x = login_rect.left + 210
    reg_y = login_rect.bottom - 60
    user32.SetCursorPos(reg_x, reg_y)
    time.sleep(0.2)
    ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0)  # LEFTDOWN
    ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)  # LEFTUP
    time.sleep(2)

    # Check if RegisterWindow opened
    try:
        app2 = Application(backend='uia').connect(path=EXE_PATH)
        reg_win = None
        for w in app2.windows():
            try:
                title = w.window_text()
                if "Регистрация" in title or "Register" in title:
                    reg_win = w
                    break
            except:
                continue
        if reg_win is None:
            # Try top_window if different from login
            top = app2.top_window()
            if top.handle != login_hwnd:
                reg_win = top

        if reg_win and reg_win.handle != login_hwnd:
            screenshot_win(reg_win, "03_register.png")
            # Close register, go back to login
            reg_win.close()
            time.sleep(1)
        else:
            print("  SKIP: Register window not found")
    except Exception as e:
        print(f"  SKIP: Register window error: {e}")

    # 2d. Login with correct credentials
    print("[4/8] Successful login...")
    # Reconnect to login window
    try:
        app = Application(backend='uia').connect(path=EXE_PATH)
        login_win = app.top_window()
    except:
        app = Application(backend='uia').start(EXE_PATH, work_dir=WORK_DIR)
        time.sleep(APP_LOAD_TIMEOUT)
        login_win = app.top_window()

    login_win.set_focus()
    time.sleep(0.5)

    # Clear and re-enter credentials
    edits = login_win.descendants(control_type="Edit")
    if len(edits) >= 1:
        edits[0].click_input()
        send_keys("^a")
        send_keys(LOGIN_USER)

    # Password field
    if len(edits) >= 2:
        edits[1].click_input()
        send_keys("{END}{BACKSPACE 30}")
        send_keys(LOGIN_PASS)
    else:
        send_keys("{TAB}")
        send_keys("{END}{BACKSPACE 30}")
        send_keys(LOGIN_PASS)

    screenshot_win(login_win, "04_login_filled.png")

    # Click ВОЙТИ
    login_btn = find_button_by_text(login_win, ["войти"])
    if login_btn:
        login_btn.click_input()
    else:
        send_keys("{ENTER}")
    time.sleep(LOGIN_WAIT)

    # --- 5. MAIN WINDOW NAVIGATION ---
    print("[5/8] Main window navigation...")
    try:
        app = Application(backend='uia').connect(path=EXE_PATH)
    except:
        pass
    main_win = app.top_window()
    main_hwnd = main_win.handle
    main_win.set_focus()
    time.sleep(1)

    # Screenshot initial page (Equipment)
    screenshot_win(main_win, "05_equipment.png")

    # Find navigation buttons
    nav_btns = find_nav_buttons(main_win)
    print(f"  Found {len(nav_btns)} nav buttons")

    # Nav order: ТЕХНИКА(0), КЛИЕНТЫ(1), АРЕНДА(2), ОТЧЁТЫ(3), ПОЛЬЗОВАТЕЛИ(4)
    page_names = ["equipment", "clients", "rentals", "reports", "users"]

    for i, name in enumerate(page_names):
        if i == 0:
            continue  # Already captured equipment
        if i < len(nav_btns):
            try:
                nav_btns[i].click_input()
                time.sleep(NAV_WAIT)
                # Re-get main_win after navigation (content changed)
                main_win = app.top_window()
                main_hwnd = main_win.handle
                screenshot_win(main_win, f"{5+i:02d}_{name}.png")
            except Exception as e:
                print(f"  SKIP nav {name}: {e}")
        else:
            print(f"  SKIP: nav button {i} ({name}) not found")

    # --- 6. REPORT TABS ---
    print("[6/8] Report tabs...")
    # Navigate to Reports first
    if len(nav_btns) > 3:
        nav_btns[3].click_input()
        time.sleep(NAV_WAIT)
        main_win = app.top_window()

    tab_items = find_tab_items(main_win)
    print(f"  Found {len(tab_items)} tabs")
    tab_names = ["active_rentals", "revenue", "utilization", "top_clients"]
    for i, tab in enumerate(tab_items):
        try:
            tab.click_input()
            time.sleep(1.5)
            fname = f"10_{tab_names[i]}.png" if i < len(tab_names) else f"10_tab{i}.png"
            screenshot_win(main_win, fname)
        except Exception as e:
            print(f"  SKIP tab {i}: {e}")

    # --- 7. DIALOGS ---
    print("[7/8] Dialog screenshots...")

    # 7a. Navigate to Equipment page, open Add dialog
    if len(nav_btns) > 0:
        nav_btns[0].click_input()
        time.sleep(NAV_WAIT)
        main_win = app.top_window()
        main_hwnd = main_win.handle

    add_btn = find_button_by_text(main_win, ["добавить"])
    if add_btn:
        add_btn.click_input()
        time.sleep(DIALOG_WAIT)
        dlg = find_app_dialog(app, main_hwnd)
        if dlg:
            screenshot_win(dlg, "11_dialog_equipment.png")
            close_dialog_safe(dlg)
            time.sleep(0.5)
        else:
            print("  SKIP: EquipmentDialog not found")
    else:
        print("  SKIP: Add button not found on Equipment page")

    # 7b. Navigate to Clients, open Add dialog
    if len(nav_btns) > 1:
        nav_btns[1].click_input()
        time.sleep(NAV_WAIT)
        main_win = app.top_window()
        main_hwnd = main_win.handle

    add_btn = find_button_by_text(main_win, ["добавить"])
    if add_btn:
        add_btn.click_input()
        time.sleep(DIALOG_WAIT)
        dlg = find_app_dialog(app, main_hwnd)
        if dlg:
            screenshot_win(dlg, "12_dialog_client.png")
            close_dialog_safe(dlg)
            time.sleep(0.5)
        else:
            print("  SKIP: ClientDialog not found")

    # 7c. Navigate to Rentals, open Add dialog
    if len(nav_btns) > 2:
        nav_btns[2].click_input()
        time.sleep(NAV_WAIT)
        main_win = app.top_window()
        main_hwnd = main_win.handle

    add_btn = find_button_by_text(main_win, ["добавить", "новая аренда", "оформить"])
    if add_btn:
        add_btn.click_input()
        time.sleep(DIALOG_WAIT)
        dlg = find_app_dialog(app, main_hwnd)
        if dlg:
            screenshot_win(dlg, "13_dialog_rental.png")
            close_dialog_safe(dlg)
            time.sleep(0.5)
        else:
            print("  SKIP: RentalDialog not found")

    # 7d. Navigate to Users, open Add dialog
    if len(nav_btns) > 4:
        nav_btns[4].click_input()
        time.sleep(NAV_WAIT)
        main_win = app.top_window()
        main_hwnd = main_win.handle

    add_btn = find_button_by_text(main_win, ["добавить"])
    if add_btn:
        add_btn.click_input()
        time.sleep(DIALOG_WAIT)
        dlg = find_app_dialog(app, main_hwnd)
        if dlg:
            screenshot_win(dlg, "14_dialog_user.png")
            close_dialog_safe(dlg)
            time.sleep(0.5)
        else:
            print("  SKIP: UserDialog not found")

    # 7e. Change Password dialog (sidebar button)
    chg_btn = find_button_by_text(main_win, ["сменить пароль", "change password"])
    if chg_btn:
        chg_btn.click_input()
        time.sleep(DIALOG_WAIT)
        dlg = find_app_dialog(app, main_hwnd)
        if dlg:
            screenshot_win(dlg, "15_dialog_change_password.png")
            close_dialog_safe(dlg)
            time.sleep(0.5)
        else:
            print("  SKIP: ChangePasswordDialog not found")

    # 7f. Delete confirmation MessageBox
    print("[8/8] Confirmation dialog & filter...")
    # Navigate to Equipment, select first row, click Delete
    if len(nav_btns) > 0:
        nav_btns[0].click_input()
        time.sleep(NAV_WAIT)
        main_win = app.top_window()
        main_hwnd = main_win.handle

    # Try to select first DataGrid row
    data_items = main_win.descendants(control_type="DataItem")
    if data_items:
        try:
            data_items[0].click_input()
            time.sleep(0.5)
        except:
            pass

    del_btn = find_button_by_text(main_win, ["удалить", "delete"])
    if del_btn:
        try:
            del_btn.click_input()
            time.sleep(1.5)
            # MessageBox should appear
            # Find it
            msg_hwnds = find_windows(title="Подтверждение", backend="uia")
            if msg_hwnds:
                msg_app = Application(backend='uia').connect(handle=msg_hwnds[0])
                msg_win = msg_app.top_window()
                screenshot_win(msg_win, "16_confirm_delete.png")
                # Click "Нет"
                no_btn = find_button_by_text(msg_win, ["нет", "no"])
                if no_btn:
                    no_btn.click_input()
                else:
                    send_keys("%{F4}")
                time.sleep(0.5)
            else:
                # Try generic approach
                dlg = find_app_dialog(app, main_hwnd)
                if dlg:
                    screenshot_win(dlg, "16_confirm_delete.png")
                    close_dialog_safe(dlg)
                else:
                    print("  SKIP: Confirm dialog not found")
        except Exception as e:
            print(f"  SKIP delete confirm: {e}")

    # 8. Equipment with search filter active
    if len(nav_btns) > 0:
        nav_btns[0].click_input()
        time.sleep(NAV_WAIT)
        main_win = app.top_window()
        main_hwnd = main_win.handle

    # Type in search box
    search_edits = main_win.descendants(control_type="Edit")
    # The search box is the first Edit in the content area (right side, x > 260)
    content_edits = [e for e in search_edits if e.rectangle().left > 260]
    if content_edits:
        content_edits[0].click_input()
        content_edits[0].type_keys("Экскаватор", with_spaces=True)
        time.sleep(1)
        screenshot_win(main_win, "17_equipment_filter.png")
        # Clear search
        content_edits[0].click_input()
        send_keys("^a{DELETE}")
        time.sleep(0.5)

    print()
    print("=== DONE ===")
    print(f"Screenshots saved to: {SCREENSHOTS_DIR}")

    # List all generated screenshots
    print()
    for f in sorted(os.listdir(SCREENSHOTS_DIR)):
        if f.endswith('.png') and f.startswith(('0', '1')):
            fpath = os.path.join(SCREENSHOTS_DIR, f)
            size_kb = os.path.getsize(fpath) / 1024
            print(f"  {f} ({size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
