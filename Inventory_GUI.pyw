# -*- coding: utf-8 -*-
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
import sys
import ctypes
from Inventory_Engine import InventoryEngine

# 設定主題
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class InventoryGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("藥局管藥自動點工小精靈 V2.0")
        self.geometry("800x600")
        
        # 初始化引擎
        self.engine = InventoryEngine()
        self.wait_after_make_var = tk.StringVar(value=str(self.engine.WAIT_AFTER_MAKE))
        
        # 狀態變數
        self.input_path = os.path.join(os.path.expanduser("~"), "Desktop", "1.htm")
        self.output_path = os.path.join(os.path.expanduser("~"), "Desktop", "2.html")
        
        self._setup_ui()
        self._update_file_info()

    def _setup_ui(self):
        # 標題欄
        self.header = ctk.CTkLabel(self, text="💊 藥局管藥自動點工小精靈", font=("Microsoft JhengHei", 28, "bold"))
        self.header.pack(pady=15)

        # 主要容器 (左右佈局)
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=10)

        # 左側控制區
        self.left_panel = ctk.CTkFrame(self.main_container, width=300)
        self.left_panel.pack(side="left", fill="both", padx=(0, 10))

        # 檔案選取
        self.btn_select = ctk.CTkButton(self.left_panel, text="📁 選取 1.htm 檔案", command=self._select_file)
        self.btn_select.pack(pady=20, padx=20)
        
        self.lbl_file = ctk.CTkLabel(self.left_panel, text="目前檔案: 1.htm", font=("Microsoft JhengHei", 12))
        self.lbl_file.pack(padx=20)

        self.wait_frame = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        self.wait_frame.pack(pady=(15, 0), padx=20, fill="x")

        self.wait_label = ctk.CTkLabel(self.wait_frame, text="製表後等待秒數", font=("Microsoft JhengHei", 12))
        self.wait_label.pack(side="left")

        self.wait_entry = ctk.CTkEntry(self.wait_frame, textvariable=self.wait_after_make_var, width=80)
        self.wait_entry.pack(side="right")

        # 統計資訊
        self.stats_frame = ctk.CTkFrame(self.left_panel, fg_color="#333333")
        self.stats_frame.pack(pady=20, padx=20, fill="x")
        
        self.lbl_total = ctk.CTkLabel(self.stats_frame, text="總筆數: --", font=("Microsoft JhengHei", 14))
        self.lbl_total.pack(pady=5)
        
        self.lbl_done = ctk.CTkLabel(self.stats_frame, text="已完成: --", font=("Microsoft JhengHei", 14), text_color="#2ECC71")
        self.lbl_done.pack(pady=5)
        
        self.lbl_remain = ctk.CTkLabel(self.stats_frame, text="剩餘: --", font=("Microsoft JhengHei", 14), text_color="#E74C3C")
        self.lbl_remain.pack(pady=5)

        # 進度條
        self.progress_label = ctk.CTkLabel(self.left_panel, text="進度: 0%", font=("Microsoft JhengHei", 12))
        self.progress_label.pack(pady=(20, 0))
        
        self.progress_bar = ctk.CTkProgressBar(self.left_panel)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10, padx=20, fill="x")

        # 右側日誌區
        self.right_panel = ctk.CTkFrame(self.main_container)
        self.right_panel.pack(side="right", fill="both", expand=True)
        
        self.log_text = ctk.CTkTextbox(self.right_panel, font=("Consolas", 12))
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.log_text.insert("0.0", "--- 系統日誌 ---\n1. 請確認已開啟「藥品收支結存作業」視窗。\n2. 本程式支援斷點續傳，會自動讀取 2.html 的進度。\n3. 執行中可按 F8 暫停，ESC 停止。\n")

        # 底部控制鈕
        self.ctrl_frame = ctk.CTkFrame(self, height=80, fg_color="transparent")
        self.ctrl_frame.pack(fill="x", side="bottom", pady=20)

        self.btn_start = ctk.CTkButton(self.ctrl_frame, text="▶ 開始執行", fg_color="#27AE60", hover_color="#219150", 
                                      font=("Microsoft JhengHei", 16, "bold"), height=45, command=self._start_task)
        self.btn_start.pack(side="left", expand=True, padx=10)

        self.btn_pause = ctk.CTkButton(self.ctrl_frame, text="⏸ 暫停", fg_color="#F39C12", hover_color="#D68910",
                                      font=("Microsoft JhengHei", 16, "bold"), height=45, command=self._toggle_pause, state="disabled")
        self.btn_pause.pack(side="left", expand=True, padx=10)

        self.btn_stop = ctk.CTkButton(self.ctrl_frame, text="⏹ 停止", fg_color="#C0392B", hover_color="#A93226",
                                     font=("Microsoft JhengHei", 16, "bold"), height=45, command=self._stop_task, state="disabled")
        self.btn_stop.pack(side="left", expand=True, padx=10)

    def _select_file(self):
        path = filedialog.askopenfilename(initialdir=self.engine.DESKTOP, title="選擇 1.htm", 
                                         filetypes=(("HTML files", "*.htm;*.html"), ("all files", "*.*")))
        if path:
            self.input_path = path
            self._update_file_info()
            self._log(f"已更換輸入檔案: {os.path.basename(path)}")

    def _update_file_info(self):
        if os.path.exists(self.input_path):
            self.lbl_file.configure(text=f"目前檔案: {os.path.basename(self.input_path)}")
            # 預判進度
            results = self.engine.load_existing_results(self.output_path)
            self.lbl_done.configure(text=f"已完成: {len(results)}")
        else:
            self.lbl_file.configure(text="警告: 找不到 1.htm", text_color="red")

    def _log(self, message):
        self.log_text.insert("end", f"[{threading.current_thread().name}] {message}\n")
        self.log_text.see("end")

    def _update_progress(self, current, total, code):
        percent = current / total
        self.progress_bar.set(percent)
        self.progress_label.configure(text=f"進度: {int(percent*100)}% ({current}/{total})")
        self.lbl_remain.configure(text=f"剩餘: {total - current}")
        self.lbl_total.configure(text=f"總筆數: {total}")

    def _start_task(self):
        if not os.path.exists(self.input_path):
            messagebox.showerror("錯誤", "找不到 1.htm，請先選擇檔案。")
            return

        try:
            wait_seconds = float(self.wait_after_make_var.get())
            self.engine.set_wait_after_make(wait_seconds)
        except ValueError:
            messagebox.showerror("錯誤", "等待秒數請輸入 0 或更大的數字。")
            return
        
        self.btn_start.configure(state="disabled")
        self.btn_pause.configure(state="normal")
        self.btn_stop.configure(state="normal")
        self.btn_select.configure(state="disabled")
        self.wait_entry.configure(state="disabled")
        
        self.log_text.delete("1.0", "end")
        self._log(f"啟動自動化流程... 製表後等待 {self.engine.WAIT_AFTER_MAKE:g} 秒")
        
        thread = threading.Thread(target=self._run_engine, daemon=True, name="Worker")
        thread.start()

    def _run_engine(self):
        count = self.engine.run_workflow(
            self.input_path, 
            self.output_path, 
            self._log, 
            self._update_progress
        )
        
        # 任務結束回傳主執行緒更新 UI
        self.after(0, lambda: self._on_task_finish(count))

    def _on_task_finish(self, count):
        self.btn_start.configure(state="normal")
        self.btn_pause.configure(state="disabled")
        self.btn_stop.configure(state="disabled")
        self.btn_select.configure(state="normal")
        self.wait_entry.configure(state="normal")
        self.btn_pause.configure(text="⏸ 暫停")
        
        self._update_file_info()
        messagebox.showinfo("自動化完成", f"作業已完成！\n總共處理了 {count} 筆藥品資料。")

    def _toggle_pause(self):
        is_paused = self.engine.toggle_pause()
        if is_paused:
            self.btn_pause.configure(text="▶ 繼續", fg_color="#2980B9")
            self._log("已點擊暫停。")
        else:
            self.btn_pause.configure(text="⏸ 暫停", fg_color="#F39C12")
            self._log("恢復執行。")

    def _stop_task(self):
        self.engine.stop()
        self._log("正在中止任務...")

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if __name__ == "__main__":
    if is_admin():
        app = InventoryGUI()
        app.mainloop()
    else:
        # 重新以管理員身分執行
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, __file__, None, 1)
