# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import time
import re
import ctypes
import tkinter as tk
import threading

_pause_event = threading.Event()
_pause_event.set()

def install_dependencies():
    required = ['pyautogui', 'pygetwindow', 'pyperclip', 'pywin32', 'Pillow', 'opencv-python']
    for package in required:
        try:
            if package == 'pywin32':
                import win32api
            elif package == 'Pillow':
                import PIL
            else:
                __import__(package)
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

try:
    install_dependencies()
    import pyautogui
    import pygetwindow as gw
    import pyperclip
    import win32api
    import win32con
except Exception as e:
    print(f"Error: {e}")
    input("Press Enter to exit...")
    sys.exit()

DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
HTML_PATH = os.path.join(DESKTOP, '1.htm')
OUTPUT_HTML = os.path.join(DESKTOP, '2.html')
WINDOW_TITLE = "藥品收支結存作業"
SCRATCH_DIR = r'C:\Users\1002vpn3\.gemini\antigravity\scratch'
IMG_PROD_CODE = os.path.join(SCRATCH_DIR, 'label_prod_code.png')
IMG_MAKE_BTN = os.path.join(SCRATCH_DIR, 'btn_make.png')

DRAG_START_X = 765 
DRAG_END_X = 855   
DRAG_Y = 95        
WAIT_AFTER_MAKE = 12 

def _run_control_window():
    ctrl = tk.Tk()
    ctrl.title("盤點控制")
    ctrl.geometry("170x65")
    ctrl.attributes('-topmost', True)
    ctrl.resizable(False, False)

    def toggle():
        if _pause_event.is_set():
            _pause_event.clear()
            btn.config(text="▶ 繼續")
        else:
            _pause_event.set()
            btn.config(text="⏸ 暫停")

    btn = tk.Button(ctrl, text="⏸ 暫停", command=toggle,
                    font=("Microsoft JhengHei", 12), padx=10, pady=6)
    btn.pack(expand=True)
    ctrl.mainloop()

def _show_done_popup():
    win = tk.Tk()
    win.title("盤點結果")
    win.geometry("260x120")
    win.attributes('-topmost', True)
    win.resizable(False, False)
    win.update_idletasks()
    x = (win.winfo_screenwidth() - 260) // 2
    y = (win.winfo_screenheight() - 120) // 2
    win.geometry(f"260x120+{x}+{y}")
    tk.Label(win, text="盤點完成!", font=("Microsoft JhengHei", 18, "bold"), pady=15).pack()
    tk.Button(win, text="好欸", command=win.destroy,
              font=("Microsoft JhengHei", 12), padx=20, pady=5).pack()
    win.mainloop()

def is_admin():
    try: return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

def check_stop_key():
    return win32api.GetAsyncKeyState(win32con.VK_ESCAPE) & 0x8000

def safe_focus():
    try:
        wins = gw.getWindowsWithTitle(WINDOW_TITLE)
        if wins:
            main_wins = [w for w in wins if w.width > 600]
            if main_wins:
                win = main_wins[0]
                if win.isMinimized: win.restore()
                win.activate()
                time.sleep(0.5)
                return True
    except: pass
    return False

def get_balance(anchor_pos):
    pyperclip.copy("")
    try:
        start_x = anchor_pos.x + DRAG_START_X
        end_x = anchor_pos.x + DRAG_END_X
        y = anchor_pos.y + DRAG_Y
        pyautogui.moveTo(start_x, y)
        time.sleep(0.1)
        pyautogui.mouseDown(button='left')
        time.sleep(0.1)
        pyautogui.moveTo(end_x, y, duration=0.3)
        time.sleep(0.1)
        pyautogui.mouseUp(button='left')
        time.sleep(0.2)
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.5)
        val = pyperclip.paste().strip()
        if val:
            return "".join(c for c in val if c.isdigit() or c == '.')
    except: pass
    return None

def handle_popup_fast():
    start_time = time.time()
    while time.time() - start_time < 5:
        wins = gw.getWindowsWithTitle(WINDOW_TITLE)
        for w in wins:
            if w.width < 600:
                try:
                    w.activate()
                    time.sleep(0.1)
                    pyautogui.hotkey('alt', 'y')
                    return True
                except: pass
        time.sleep(0.1)
    pyautogui.hotkey('alt', 'y')
    return False

def process_drug(code):
    _pause_event.wait()
    if check_stop_key(): return "STOP"
    if not safe_focus(): return None
    pos = pyautogui.locateCenterOnScreen(IMG_PROD_CODE, confidence=0.7)
    if not pos: return None
    pyautogui.click(pos.x + 120, pos.y)
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.press('backspace')
    pyperclip.copy(code)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.3)
    
    # --- BC211401G0 特別處理 ---
    if code == "BC211401G0":
        handle_popup_fast()
        time.sleep(0.5)
        
    make_pos = pyautogui.locateCenterOnScreen(IMG_MAKE_BTN, confidence=0.7)
    if not make_pos: return None
    pyautogui.click(make_pos)
    handle_popup_fast()
    time.sleep(WAIT_AFTER_MAKE)
    return get_balance(pos)

def main():
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, __file__, None, 1)
        return

    print("=== Pharmacy Automation Running ===")
    print(f"Target: {HTML_PATH}")
    print("Press ESC to STOP.")
    
    if not os.path.exists(HTML_PATH):
        print("Error: 1.htm not found on Desktop.")
        input("Press Enter to exit...")
        return

    try:
        # 讀取 1.htm 時使用 big5
        with open(HTML_PATH, 'r', encoding='big5', errors='ignore') as f:
            html_content = f.read()
    except Exception as e:
        print(f"Read error: {e}")
        input("Press Enter to exit...")
        return

    codes = re.findall(r'<FONT FACE="[^"]+" SIZE=3>([A-Z0-9]{10})</FONT>', html_content)
    unique_codes = []
    for c in codes:
        if c not in unique_codes: unique_codes.append(c)

    print(f"Loaded {len(unique_codes)} drugs.")

    threading.Thread(target=_run_control_window, daemon=True).start()
    time.sleep(0.5)

    results = {}
    try:
        for i, code in enumerate(unique_codes):
            print(f"Progress: {i+1}/{len(unique_codes)} | {code}", end="\r")
            bal = process_drug(code)
            if bal == "STOP": break
            if bal: results[code] = bal
            time.sleep(0.5)
    except Exception as e:
        print(f"\nError: {e}")

    print("\nSaving 2.html...")
    processed_html = html_content
    for code, balance in results.items():
        pattern = rf'(<TR>.*?{code}.*?)(</TR>)'
        replacement = rf'\1<TD><FONT COLOR="BLUE" SIZE=3><B>{balance}</B></FONT></TD>\2'
        processed_html = re.sub(pattern, replacement, processed_html, count=1, flags=re.DOTALL)

    try:
        # 寫入 2.html 時使用 big5 以確保瀏覽器顯示正常
        with open(OUTPUT_HTML, 'w', encoding='big5', errors='replace') as f:
            f.write(processed_html)
        print(f"Success! Created 2.html. Processed: {len(results)}")
    except Exception as e:
        print(f"Save Error: {e}")

    _show_done_popup()

if __name__ == "__main__":
    main()
