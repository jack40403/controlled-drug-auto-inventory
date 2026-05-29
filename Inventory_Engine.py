# -*- coding: utf-8 -*-
import os
import time
import re
import threading
import pyautogui
import pygetwindow as gw
import pyperclip
import win32api
import win32con

class InventoryEngine:
    def __init__(self, wait_after_make=12):
        self.is_running = False
        self.is_paused = False
        self.stop_event = threading.Event()
        
        # 設定與路徑
        self.DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
        self.SCRATCH_DIR = r'C:\Users\1002vpn3\.gemini\antigravity\scratch'
        self.IMG_PROD_CODE = os.path.join(self.SCRATCH_DIR, 'label_prod_code.png')
        self.IMG_MAKE_BTN = os.path.join(self.SCRATCH_DIR, 'btn_make.png')
        
        # 座標偏移 (V23 參數)
        self.DRAG_START_X = 765 
        self.DRAG_END_X = 855   
        self.DRAG_Y = 95        
        self.WAIT_AFTER_MAKE = wait_after_make
        self.WINDOW_TITLE = "藥品收支結存作業"

        pyautogui.PAUSE = 0.5
        pyautogui.FAILSAFE = True

    def set_wait_after_make(self, seconds):
        seconds = float(seconds)
        if seconds < 0:
            raise ValueError("Wait seconds must be 0 or greater.")
        self.WAIT_AFTER_MAKE = seconds

    def check_keys(self):
        """檢查中止(ESC)與暫停(F8)鍵"""
        if win32api.GetAsyncKeyState(win32con.VK_ESCAPE) & 0x8000:
            return "STOP"
        if win32api.GetAsyncKeyState(0x77) & 0x8000: # F8
            return "PAUSE"
        return None

    def load_existing_results(self, path):
        """從 2.html 讀取已有的進度"""
        if not os.path.exists(path): return {}
        try:
            with open(path, 'r', encoding='big5', errors='ignore') as f:
                content = f.read()
            found = {}
            # 匹配代碼與其後的藍色數字結果
            # 格式: ([A-Z0-9]{10}).*?<TD><FONT COLOR="BLUE" SIZE=3><B>([\d.]+)</B></FONT></TD>
            pattern = r'([A-Z0-9]{10}).*?<TD><FONT COLOR="BLUE" SIZE=3><B>([\d.]+)</B></FONT></TD>'
            matches = re.findall(pattern, content, re.DOTALL)
            for code, bal in matches:
                found[code] = bal
            return found
        except:
            return {}

    def safe_focus(self):
        try:
            wins = gw.getWindowsWithTitle(self.WINDOW_TITLE)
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

    def handle_popup_fast(self):
        start_time = time.time()
        while time.time() - start_time < 5:
            if self.stop_event.is_set(): return False
            wins = gw.getWindowsWithTitle(self.WINDOW_TITLE)
            for w in wins:
                if 0 < w.width < 600:
                    try:
                        w.activate()
                        time.sleep(0.1)
                        pyautogui.hotkey('alt', 'y')
                        return True
                    except: pass
            time.sleep(0.1)
        pyautogui.hotkey('alt', 'y')
        return False

    def get_balance(self, anchor_pos):
        pyperclip.copy("")
        try:
            start_x = anchor_pos.x + self.DRAG_START_X
            end_x = anchor_pos.x + self.DRAG_END_X
            y = anchor_pos.y + self.DRAG_Y
            pyautogui.moveTo(start_x, y)
            time.sleep(0.2)
            pyautogui.mouseDown(button='left')
            time.sleep(0.1)
            pyautogui.moveTo(end_x, y, duration=0.8)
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

    def run_workflow(self, input_path, output_path, log_callback, progress_callback):
        self.is_running = True
        self.is_paused = False
        self.stop_event.clear()
        
        try:
            # 1. 讀取 1.htm
            with open(input_path, 'r', encoding='big5', errors='ignore') as f:
                html_content = f.read()
            
            codes = re.findall(r'<FONT FACE="[^"]+" SIZE=3>([A-Z0-9]{10})</FONT>', html_content)
            unique_codes = []
            for c in codes:
                if c not in unique_codes: unique_codes.append(c)
            
            total = len(unique_codes)
            log_callback(f"載入完成，共 {total} 筆藥品資料。")
            
            # 2. 讀取舊進度 (2.html)
            results = self.load_existing_results(output_path)
            if results:
                log_callback(f"偵測到舊進度，已完成 {len(results)} 筆，將自動跳過。")
            
            # 3. 開始執行
            for i, code in enumerate(unique_codes):
                # 檢查停止信號
                if self.stop_event.is_set(): break
                
                # 更新進度條
                progress_callback(i + 1, total, code)
                
                # 檢查是否已處理
                if code in results:
                    log_callback(f"[{i+1}/{total}] {code} 已有數據，跳過。")
                    continue
                
                # 暫停處理
                while self.is_paused:
                    time.sleep(0.5)
                    if self.stop_event.is_set(): break
                
                # 檢查鍵盤暫停/停止
                key_status = self.check_keys()
                if key_status == "STOP":
                    log_callback("偵測到 ESC，中止執行...")
                    break
                elif key_status == "PAUSE" or self.is_paused:
                    log_callback("暫停中... 按下 F8 或點擊繼續...")
                    self.is_paused = True
                    time.sleep(1)
                    while self.is_paused:
                        if self.check_keys() == "PAUSE":
                            self.is_paused = False
                            log_callback("繼續執行。")
                            time.sleep(1)
                            break
                        time.sleep(0.2)

                # 核心執行流程
                log_callback(f"[{i+1}/{total}] 正在處理: {code}")
                
                if not self.safe_focus():
                    log_callback("警告: 找不到視窗，請確保系統已開啟。")
                    time.sleep(2)
                    continue

                # 找代碼欄位並輸入
                pos = pyautogui.locateCenterOnScreen(self.IMG_PROD_CODE, confidence=0.7)
                if not pos:
                    log_callback("錯誤: 找不到代碼輸入欄位 (請勿遮擋視窗)。")
                    continue
                
                pyautogui.click(pos.x + 120, pos.y)
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.press('backspace')
                pyperclip.copy(code)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(0.3)
                
                if code == "BC211401G0":
                    self.handle_popup_fast()
                    time.sleep(0.5)
                
                # 點擊製作
                make_pos = pyautogui.locateCenterOnScreen(self.IMG_MAKE_BTN, confidence=0.7)
                if not make_pos:
                    log_callback("錯誤: 找不到「製作」按鈕。")
                    continue
                pyautogui.click(make_pos)
                self.handle_popup_fast()
                
                # 等待
                time.sleep(self.WAIT_AFTER_MAKE)
                
                # 讀取餘額
                bal = self.get_balance(pos)
                if bal:
                    results[code] = bal
                    log_callback(f"成功獲取餘額: {bal}")
                else:
                    log_callback(f"失敗: 無法讀取餘額。")
                
                time.sleep(0.5)

            # 4. 存檔 2.html
            log_callback("正在生成 2.html...")
            processed_html = html_content
            for c, b in results.items():
                pattern = rf'(<TR>.*?{c}.*?)(</TR>)'
                replacement = rf'\1<TD><FONT COLOR="BLUE" SIZE=3><B>{b}</B></FONT></TD>\2'
                processed_html = re.sub(pattern, replacement, processed_html, count=1, flags=re.DOTALL)
            
            with open(output_path, 'w', encoding='big5', errors='replace') as f:
                f.write(processed_html)
            
            log_callback(f"任務結束！總共處理了 {len(results)} 筆數據。")
            return len(results)

        except Exception as e:
            log_callback(f"發生嚴重錯誤: {e}")
            return 0
        finally:
            self.is_running = False

    def stop(self):
        self.stop_event.set()
        self.is_running = False
        self.is_paused = False

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        return self.is_paused
