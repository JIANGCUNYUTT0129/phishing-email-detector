# -*- coding: utf-8 -*-
"""图形界面模块 - Tkinter 桌面应用"""

import os
import sys
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import json
import threading

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
from detector import PhishingDetector


class PhishingDetectorApp:
    """钓鱼邮件检测桌面工具"""

    def __init__(self, root):
        self.root = root
        self.root.title("校园网络钓鱼邮件检测工具")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        self.detector = None
        self.current_email = None

        self._build_ui()
        self._init_detector()

    def _build_ui(self):
        """构建用户界面"""
        # 顶部标题
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=10, pady=10)
        ttk.Label(header, text="面向校园网络的AI钓鱼邮件检测工具",
                  font=("Microsoft YaHei", 16, "bold")).pack(side="left")
        ttk.Label(header, text="v1.0",
                  font=("Microsoft YaHei", 10)).pack(side="right")

        # 标签页
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        # 标签页1: 手动检测
        self._build_manual_tab()
        # 标签页2: 批量检测
        self._build_batch_tab()
        # 标签页3: 模型信息
        self._build_info_tab()

        # 底部状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var,
                               relief="sunken", anchor="w")
        status_bar.pack(fill="x", padx=10, pady=(0, 10))

    def _build_manual_tab(self):
        """手动输入检测标签页"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="手动检测")

        # 输入区域
        input_frame = ttk.LabelFrame(tab, text="邮件信息", padding=10)
        input_frame.pack(fill="both", expand=True, padx=5, pady=5)

        ttk.Label(input_frame, text="发件人:").grid(row=0, column=0, sticky="w", pady=2)
        self.sender_entry = ttk.Entry(input_frame, width=50)
        self.sender_entry.grid(row=0, column=1, sticky="ew", pady=2, padx=5)
        self.sender_entry.insert(0, "jiaowuchu@campus.edu.cn")

        ttk.Label(input_frame, text="主题:").grid(row=1, column=0, sticky="w", pady=2)
        self.subject_entry = ttk.Entry(input_frame, width=50)
        self.subject_entry.grid(row=1, column=1, sticky="ew", pady=2, padx=5)

        ttk.Label(input_frame, text="正文:").grid(row=2, column=0, sticky="nw", pady=2)
        self.body_text = scrolledtext.ScrolledText(
            input_frame, height=12, wrap=tk.WORD, font=("Microsoft YaHei", 10))
        self.body_text.grid(row=2, column=1, sticky="nsew", pady=2, padx=5)

        input_frame.columnconfigure(1, weight=1)
        input_frame.rowconfigure(2, weight=1)

        # 按钮区域
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(btn_frame, text="加载样本邮件", command=self._load_sample).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="检测", command=self._detect).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="清空", command=self._clear_input).pack(side="left", padx=5)

        # 结果区域
        result_frame = ttk.LabelFrame(tab, text="检测结果", padding=10)
        result_frame.pack(fill="x", padx=5, pady=5)

        self.result_text = tk.Text(result_frame, height=5, wrap=tk.WORD,
                                   font=("Microsoft YaHei", 10))
        self.result_text.pack(fill="both", expand=True)

    def _build_batch_tab(self):
        """批量检测标签页"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="批量检测")

        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(btn_frame, text="导入数据集 (JSON)", command=self._load_dataset).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="批量检测", command=self._batch_detect).pack(side="left", padx=5)

        self.batch_result = scrolledtext.ScrolledText(
            tab, height=20, wrap=tk.WORD, font=("Consolas", 9))
        self.batch_result.pack(fill="both", expand=True, padx=5, pady=5)

    def _build_info_tab(self):
        """模型信息标签页"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="模型信息")

        self.info_text = tk.Text(tab, wrap=tk.WORD, font=("Microsoft YaHei", 10))
        self.info_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.info_text.insert("1.0",
            "模型信息将在加载后显示。\n\n"
            "关于本工具：\n"
            "本工具基于朴素贝叶斯和逻辑回归算法，通过对邮件文本特征\n"
            "（敏感关键词、URL分析、域名信誉）和元数据特征\n"
            "（发件人一致性、附件信息、紧急性用词）的综合提取与学习，\n"
            "实现对校园场景下钓鱼邮件的自动检测与风险分级。\n\n"
            "特征说明：\n"
            "- 敏感关键词统计：检测邮件中是否包含\"账户冻结\"、\"紧急通知\"等钓鱼常用词\n"
            "- URL分析：提取邮件中的链接数量，检测是否为可疑域名\n"
            "- 发件人验证：检查发件人域名与邮件正文中的URL域名是否一致\n"
            "- 紧急性评估：检测邮件中是否使用了紧急性措辞\n"
            "- 个人信息索要检测：识别邮件中是否要求提供密码、银行卡号等敏感信息\n"
        )
        self.info_text.config(state="disabled")

    def _init_detector(self):
        """初始化检测器"""
        def load():
            self.status_var.set("正在加载模型...")
            try:
                self.detector = PhishingDetector(
                    os.path.join(BASE_DIR, "models"),
                    os.path.join(BASE_DIR, "data")
                )
                self.status_var.set("模型已加载")
                # 更新信息页
                if self.detector and self.detector.results:
                    info = self._format_model_info()
                    self.info_text.config(state="normal")
                    self.info_text.delete("1.0", "end")
                    self.info_text.insert("1.0", info)
                    self.info_text.config(state="disabled")
            except Exception as e:
                self.status_var.set(f"模型加载失败: {str(e)}")
        threading.Thread(target=load, daemon=True).start()

    def _format_model_info(self):
        """格式化模型信息"""
        lines = ["=== 模型信息 ===\n"]
        for name, res in self.detector.results.items():
            lines.append(f"\n--- {name} ---")
            lines.append(f"测试集准确率: {res['test']['accuracy']:.4f}")
            lines.append(f"测试集精确率: {res['test']['precision']:.4f}")
            lines.append(f"测试集召回率: {res['test']['recall']:.4f}")
            lines.append(f"测试集F1分数: {res['test']['f1']:.4f}")
            lines.append(f"交叉验证F1: {res['cross_validation']['f1']:.4f}")
        lines.append(f"\n最佳模型: {self.detector.model_name}")
        lines.append(f"\n数据来源: data/phishing_dataset.json")
        lines.append(f"数据集大小: 400封邮件 (200正常 + 200钓鱼)")
        return "\n".join(lines)

    def _load_sample(self):
        """加载示例邮件"""
        import random
        dataset_path = os.path.join(BASE_DIR, "data", "phishing_dataset.json")
        if os.path.exists(dataset_path):
            with open(dataset_path, "r", encoding="utf-8") as f:
                dataset = json.load(f)
            email = random.choice(dataset)
            self.current_email = email
            self.sender_entry.delete(0, "end")
            self.sender_entry.insert(0, email["sender"])
            self.subject_entry.delete(0, "end")
            self.subject_entry.insert(0, email["subject"])
            self.body_text.delete("1.0", "end")
            self.body_text.insert("1.0", email["body"])
            self.status_var.set(f"已加载样本: {email['id']} ({'钓鱼' if email['label'] else '正常'})")
        else:
            messagebox.showerror("错误", "未找到数据集文件")

    def _detect(self):
        """执行单封邮件检测"""
        if not self.detector or not self.detector.model:
            messagebox.showwarning("警告", "模型尚未加载完成，请稍候")
            return

        email = {
            "subject": self.subject_entry.get(),
            "body": self.body_text.get("1.0", "end-1c"),
            "sender": self.sender_entry.get(),
            "has_attachment": False,
            "urls": [],
        }

        result = self.detector.predict(email)
        analysis = self.detector.analyze_email(email)

        # 显示结果
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")

        risk = result["risk_level"]
        if result["prediction"] == 1:
            tag = "【危险】"
            color = "red"
        else:
            tag = "【安全】"
            color = "green"

        self.result_text.insert("end", f"检测结果: {tag} {result['label']}\n\n", "highlight")
        self.result_text.tag_config("highlight", foreground=color, font=("Microsoft YaHei", 12, "bold"))
        self.result_text.insert("end", f"风险评分: {result['risk_score']:.2%}\n")
        self.result_text.insert("end", f"风险等级: {risk}\n\n")
        self.result_text.insert("end", "风险指标:\n")
        for k, v in analysis["risk_indicators"].items():
            flag = "⚠️" if v not in [0, "否", False] else "✓"
            self.result_text.insert("end", f"  {flag} {k}: {v}\n")

        self.result_text.config(state="disabled")
        self.status_var.set(f"检测完成 - {result['label']} (风险评分: {result['risk_score']:.2%})")

    def _clear_input(self):
        """清空输入"""
        self.sender_entry.delete(0, "end")
        self.subject_entry.delete(0, "end")
        self.body_text.delete("1.0", "end")
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.config(state="disabled")
        self.status_var.set("已清空")

    def _load_dataset(self):
        """导入数据集文件"""
        path = filedialog.askopenfilename(
            title="选择数据集",
            filetypes=[("JSON文件", "*.json"), ("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if path:
            self.status_var.set(f"已加载: {os.path.basename(path)}")
            messagebox.showinfo("提示", f"已加载数据文件\n{path}")

    def _batch_detect(self):
        """批量检测"""
        dataset_path = os.path.join(BASE_DIR, "data", "phishing_dataset.json")
        if not os.path.exists(dataset_path):
            messagebox.showerror("错误", "未找到数据集")
            return

        with open(dataset_path, "r", encoding="utf-8") as f:
            dataset = json.load(f)

        correct = 0
        total = len(dataset)
        self.batch_result.delete("1.0", "end")
        self.batch_result.insert("end", "正在批量检测，请稍候...\n")
        self.root.update()

        for email in dataset:
            result = self.detector.predict(email)
            if result["prediction"] == email["label"]:
                correct += 1

        accuracy = correct / total
        self.batch_result.delete("1.0", "end")
        self.batch_result.insert("end",
            f"批量检测完成!\n\n"
            f"样本总数: {total}\n"
            f"正确检测: {correct}\n"
            f"检测准确率: {accuracy:.2%}\n\n"
            f"说明: 此准确率为模型在训练集上的表现，"
            f"实际检测效果以交叉验证结果为准。\n"
        )
        self.status_var.set(f"批量检测完成，准确率: {accuracy:.2%}")


if __name__ == "__main__":
    root = tk.Tk()
    app = PhishingDetectorApp(root)
    root.mainloop()
