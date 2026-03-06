import time
import sys
import io
from pywinauto import Application, Desktop

# Force UTF-8 output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

EXE_PATH = r"C:\Users\Ernesto\Desktop\Ананас\ToolDrive\bin\Release\net8.0-windows\ToolDrive.exe"

try:
    app = Application(backend='uia').connect(path=EXE_PATH)
    main_win = app.top_window()
    print(f"Window: {main_win.window_text()}")
    print(f"Window size: {main_win.rectangle()}")

    print("\nAll buttons:")
    for i, btn in enumerate(main_win.descendants(control_type="Button")):
        txt = btn.window_text()
        rect = btn.rectangle()
        print(f"  [{i}] text='{txt}' rect={rect}")

    print("\nAll text blocks:")
    for i, tb in enumerate(main_win.descendants(control_type="Text")):
        txt = tb.window_text()
        if txt.strip():
            rect = tb.rectangle()
            print(f"  [{i}] text='{txt}' rect=({rect.left},{rect.top})")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
