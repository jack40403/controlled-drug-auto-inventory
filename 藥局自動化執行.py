# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import time
import re
import ctypes

# --- 芸瑼Ｘ乩蒂摰鋆蝻箏撌亙瑕 ---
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
            print(f"甇典鋆敹閬蝯隞: {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

print("甇冽炎亙瑁啣嚗隢蝔...")
try:
    install_dependencies()
except Exception as e:
    print(f"啣瑼Ｘ亙仃嚗隢蝣箔撌脤亦雯頝: {e}")

# --- 曉冽迤撘頛亙極瑕 ---
try:
    import pyautogui
    import pygetwindow as gw
    import pyperclip
    import win32api
    import win32con
except Exception as e:
    print(f"頛亙極瑕憭望: {e}")
    input(" Enter 萇...")
    sys.exit()

# --- Configuration ---
# 蝣箔頝臬摰冽迤蝣
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
HTML_PATH = os.path.join(DESKTOP, '1.htm')
OUTPUT_HTML = os.path.join(DESKTOP, '2.html')
WINDOW_TITLE = "亙嗆舐摮雿璆"

# 曄蔭典憪撌乩桅
SCRATCH_DIR = r'C:\Users\1002vpn3\.gemini\antigravity\scratch'
IMG_PROD_CODE = os.path.join(SCRATCH_DIR, 'label_prod_code.png')
IMG_MAKE_BTN = os.path.join(SCRATCH_DIR, 'btn_make.png')

# ⊥ (V23)
DRAG_START_X = 765 
DRAG_END_X = 855   
DRAG_Y = 95        
WAIT_AFTER_MAKE = 12 

pyautogui.FAILSAFE = True

def is_admin():
    try: return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

def check_stop_key():
    return win32api.GetAsyncKeyState(win32con.VK_ESCAPE) & 0x8000

def safe_focus():
    try:
        wins = gw.getWindowsWithTitle(WINDOW_TITLE)
        if wins:
            # 曉箔蜓閬蝒 (撣詨祝摨西憭)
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
        time.sleep(0.3)
        pyautogui.mouseDown(button='left')
        time.sleep(0.2)
        pyautogui.moveTo(end_x, y, duration=1.0)
        time.sleep(0.2)
        pyautogui.mouseUp(button='left')
        time.sleep(0.3)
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
            if w.width < 600: # 航賣臬蝒
                try:
                    w.activate()
                    time.sleep(0.1)
                    pyautogui.hotkey('alt', 'y')
                    return True
                except: pass
        time.sleep(0.1)
    pyautogui.hotkey('alt', 'y') # 撘瑕嗆銝甈
    return False

def process_drug(code):
    if check_stop_key(): return "STOP"
    if not safe_focus(): return None
    
    # 撠曉箸暺
    pos = pyautogui.locateCenterOnScreen(IMG_PROD_CODE, confidence=0.7)
    if not pos: return None
    
    # 頛詨乩誨蝣
    pyautogui.click(pos.x + 120, pos.y)
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.press('backspace')
    pyperclip.copy(code)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.3)
    
    # --- BC211401G0 特別處理 ---
    if code == "BC211401G0":
        print(f"偵測到特定藥品 {code}，處理輸入後彈窗...")
        handle_popup_fast()
        time.sleep(0.5)
    
    # 暺鋆賭
    make_pos = pyautogui.locateCenterOnScreen(IMG_MAKE_BTN, confidence=0.7)
    if not make_pos: return None
    pyautogui.click(make_pos)
    
    # 敶蝒
    handle_popup_fast()
    
    # 蝑敺湔
    time.sleep(WAIT_AFTER_MAKE)
    
    # 霈詨
    return get_balance(pos)

def main():
    if not is_admin():
        print("甇刻瘙蝞∠⊥...")
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, __file__, None, 1)
        return

    print("="*50)
    print("   亙摨怠芸瑁蝔撘 (V23-蝛拙)   ")
    print("="*50)
    print(f"皜祈岫瑼獢: {HTML_PATH}")
    print(f"蝑敺: {WAIT_AFTER_MAKE} 蝘 | 甇ａ: ESC")
    print("-" * 50)
    
    if not os.path.exists(HTML_PATH):
        print(f"航炊嚗冽Ｘ曆 1.htm")
        input("\n Enter 萇...")
        return

    try:
        with open(HTML_PATH, 'r', encoding='big5', errors='ignore') as f:
            html_content = f.read()
    except Exception as e:
        print(f"航炊嚗瑼獢霈憭望 - {e}")
        input("\n Enter 萇...")
        return

    codes = re.findall(r'<FONT FACE="[^"]+" SIZE=3>([A-Z0-9]{10})</FONT>', html_content)
    unique_codes = []
    for c in codes:
        if c not in unique_codes: unique_codes.append(c)

    print(f"頛伐望 {len(unique_codes)} 亙敺")
    
    results = {}
    try:
        for i, code in enumerate(unique_codes):
            print(f"脣漲: {i+1}/{len(unique_codes)} | 銝: {code}", end="\r")
            bal = process_drug(code)
            if bal == "STOP": 
                print("\n\n[菜葫 ESC] 甇Ｗ瑁銝血瑼...")
                break
            if bal: 
                results[code] = bal
            time.sleep(0.5)
    except Exception as e:
        print(f"\n瑁潛啣虜: {e}")

    print(f"\n\n摰ｇ甇函 2.html...")
    processed_html = html_content
    for code, balance in results.items():
        pattern = rf'(<TR>.*?{code}.*?)(</TR>)'
        replacement = rf'\1<TD><FONT COLOR="BLUE" SIZE=3><B>{balance}</B></FONT></TD>\2'
        processed_html = re.sub(pattern, replacement, processed_html, count=1, flags=re.DOTALL)

    try:
        with open(OUTPUT_HTML, 'w', encoding='big5', errors='replace') as f:
            f.write(processed_html)
        print(f"摮瑼嚗頝臬: {OUTPUT_HTML}")
        print(f"勗 {len(results)} 鞈湔啜")
    except Exception as e:
        print(f"摮瑼憭望: {e}")

    print("\n" + "="*50)
    input("瑁摰Ｕ Enter 菟閬蝒...")

if __name__ == "__main__":
    main()
