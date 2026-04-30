# -*- coding: utf-8 -*-
import os
import sys
import time
import re
import ctypes
from Inventory_Engine import InventoryEngine

def main():
    engine = InventoryEngine()
    
    # 檢查權限
    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("正在提升管理員權限...")
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, __file__, None, 1)
        return

    print("="*50)
    print("   藥局管藥自動化點工小精靈 (終端機版 V2.0)   ")
    print("="*50)
    print("功能：斷點續傳、F8暫停、ESC中止")
    print("-" * 50)

    input_path = os.path.join(engine.DESKTOP, '1.htm')
    output_path = os.path.join(engine.DESKTOP, '2.html')

    if not os.path.exists(input_path):
        print(f"錯誤: 桌面找不到 1.htm")
        input("按 Enter 結束...")
        return

    def console_log(msg):
        print(f"> {msg}")

    def console_progress(current, total, code):
        percent = (current / total) * 100
        print(f"進度: {current}/{total} ({percent:.1f}%) | 當前: {code}", end="\r")

    count = engine.run_workflow(input_path, output_path, console_log, console_progress)
    
    print("\n" + "="*50)
    print(f"作業完成！總共處理了 {count} 筆。")
    print("="*50)
    input("按 Enter 結束...")

if __name__ == "__main__":
    main()
