# -*- coding: utf-8 -*-
import subprocess
import sys
import os

def main():
    # 取得當前目錄
    current_dir = os.path.dirname(os.path.abspath(__file__))
    gui_script = os.path.join(current_dir, "Inventory_GUI.pyw")
    
    if os.path.exists(gui_script):
        print("正在啟動 GUI 介面版本...")
        # 使用 pythonw 啟動以避免彈出額外的黑視窗
        try:
            subprocess.Popen([sys.executable.replace("python.exe", "pythonw.exe"), gui_script])
        except:
            subprocess.Popen([sys.executable, gui_script])
    else:
        print("找不到 Inventory_GUI.pyw，請確認檔案是否存在。")
        input("按 Enter 結束...")

if __name__ == "__main__":
    main()
