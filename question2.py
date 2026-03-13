import tkinter as tk
from tkinter import messagebox, scrolledtext
import customtkinter as ctk
import requests
import random
import time
import threading

# 设置界面风格
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class SurveyApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("自动化问卷助手")
        self.geometry("500x600")

        # --- 输入表单 ---
        self.label_id = ctk.CTkLabel(self, text="问卷 ID (URL中的长数字):")
        self.label_id.pack(pady=(20, 0))
        self.entry_url_id = ctk.CTkEntry(self, width=300)
        self.entry_url_id.insert(0, "1215942273477390336")
        self.entry_url_id.pack(pady=5)

        self.label_res = ctk.CTkLabel(self, text="RESEARCHER_ID:")
        self.label_res.pack(pady=10)
        self.entry_res = ctk.CTkEntry(self, width=300)
        self.entry_res.insert(0, "1101260758185938944")
        self.entry_res.pack(pady=5)

        self.label_runs = ctk.CTkLabel(self, text="提交总次数:")
        self.label_runs.pack(pady=10)
        self.entry_runs = ctk.CTkEntry(self, width=100)
        self.entry_runs.insert(0, "10")
        self.entry_runs.pack(pady=5)

        self.label_int = ctk.CTkLabel(self, text="间隔时间 (秒):")
        self.label_int.pack(pady=10)
        self.entry_int = ctk.CTkEntry(self, width=100)
        self.entry_int.insert(0, "30")
        self.entry_int.pack(pady=5)

        # --- 控制按钮 ---
        self.btn_run = ctk.CTkButton(self, text="开始任务", command=self.start_thread)
        self.btn_run.pack(pady=20)

        # --- 日志显示 ---
        self.log_area = scrolledtext.ScrolledText(self, width=60, height=15, font=("Consolas", 10))
        self.log_area.pack(pady=10, padx=10)

        self.running = False

    def log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)

    def start_thread(self):
        if not self.running:
            self.running = True
            thread = threading.Thread(target=self.run_tasks, daemon=True)
            thread.start()
            self.btn_run.configure(state="disabled", text="运行中...")

    def run_tasks(self):
        url_id = self.entry_url_id.get()
        res_id = self.entry_res.get()
        try:
            total = int(self.entry_runs.get())
            interval = int(self.entry_int.get())
        except:
            messagebox.showerror("错误", "次数和间隔必须是数字")
            self.reset_btn()
            return

        api_url = f"https://ys.ecaisys.com/api/questionnaire/{url_id}/filling"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Content-Type": "application/json;charset=UTF-8"
        }

        for i in range(1, total + 1):
            self.log(f"--- 正在执行第 {i}/{total} 次 ---")
            try:
                # 获取结构
                resp = requests.get(api_url, headers=headers, timeout=10)
                questions = resp.json().get("questions", [])
                
                # 构造逻辑 (简化版，保留原逻辑)
                answers = []
                for q in questions:
                    opts = q.get("options", [])
                    if opts:
                        sel = random.choice(opts)
                        answers.append({"questionId": q.get("id"), "index": sel.get("index"), "description": sel.get("description")})

                payload = {
                    "answers": answers,
                    "duration": random.randint(150, 250),
                    "researcher": res_id,
                    "userId": res_id,
                    "ways": "1"
                }

                # 提交
                post_resp = requests.post(api_url, headers=headers, json=payload)
                if post_resp.status_code == 200:
                    self.log("✅ 成功提交")
                else:
                    self.log(f"❌ 失败: {post_resp.status_code}")

            except Exception as e:
                self.log(f"⚠️ 报错: {str(e)}")

            if i < total:
                time.sleep(interval)

        self.log("\n✨ 所有任务已完成！")
        self.reset_btn()

    def reset_btn(self):
        self.running = False
        self.btn_run.configure(state="normal", text="开始任务")

if __name__ == "__main__":
    app = SurveyApp()
    app.mainloop()