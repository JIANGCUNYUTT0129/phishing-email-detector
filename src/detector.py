# -*- coding: utf-8 -*-
"""检测推理模块 - 加载模型对单封或多封邮件进行检测"""

import os
import joblib
import numpy as np
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import FeatureExtractor

class PhishingDetector:
    """钓鱼邮件检测器"""

    def __init__(self, model_dir=None, data_dir=None):
        self.model_dir = model_dir or os.path.join(os.path.dirname(__file__), "..", "models")
        self.data_dir = data_dir or os.path.join(os.path.dirname(__file__), "..", "data")
        self.model = None
        self.model_name = None
        self.feature_extractor = None
        self.results = None
        self._load_dependencies()

    def _load_dependencies(self):
        """加载模型和相关依赖"""
        model_path = os.path.join(self.model_dir, "phishing_model.joblib")
        if os.path.exists(model_path):
            data = joblib.load(model_path)
            self.model = data["model"]
            self.model_name = data.get("model_name", "unknown")
            self.results = data.get("results", {})
        else:
            print("警告: 未找到训练好的模型，请先运行 train_pipeline.py")
            return

        keyword_path = os.path.join(self.data_dir, "sensitive_keywords.txt")
        domain_path = os.path.join(self.data_dir, "suspicious_domains.txt")
        self.feature_extractor = FeatureExtractor(keyword_path, domain_path)

        # 加载数据集并拟合 TF-IDF 向量化器
        json_path = os.path.join(self.data_dir, "phishing_dataset.json")
        if os.path.exists(json_path):
            import json
            with open(json_path, "r", encoding="utf-8") as f:
                dataset = json.load(f)
            texts = [e["subject"] + "\n" + e["body"] for e in dataset]
            self.feature_extractor.fit_tfidf(texts)

    def predict(self, email):
        """预测单封邮件"""
        if self.model is None:
            return {"error": "模型未加载"}
        X = self.feature_extractor.extract_all([email], fit_tfidf=False)
        proba = self.model.predict_proba(X)[0]
        pred = self.model.predict(X)[0]
        risk_score = float(proba[1])
        return {
            "prediction": int(pred),
            "risk_score": risk_score,
            "risk_level": "高风险" if risk_score > 0.7 else (
                "中风险" if risk_score > 0.3 else "低风险"),
            "label": "钓鱼邮件" if pred == 1 else "正常邮件",
        }

    def predict_batch(self, emails):
        """批量预测"""
        return [self.predict(e) for e in emails]

    def analyze_email(self, email):
        """详细分析邮件特征"""
        fe = self.feature_extractor
        sf = fe.extract_structural_features(email)
        full_text = email.get("subject", "") + "\n" + email.get("body", "")
        return {
            "subject": email.get("subject", ""),
            "sender": email.get("sender", ""),
            "features": sf,
            "risk_indicators": {
                "敏感关键词": sf["keyword_count"],
                "URL数量": sf["url_count"],
                "可疑域名": "是" if sf["has_suspicious_domain"] else "否",
                "发件人域名不匹配": "是" if sf["sender_mismatch"] else "否",
                "紧急性用词": sf["urgency_score"],
                "索要个人信息": sf["personal_info_request"],
            },
        }
