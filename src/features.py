# -*- coding: utf-8 -*-
"""特征提取模块 - 从邮件中提取文本特征与元数据特征"""

import re
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

class FeatureExtractor:
    """邮件特征提取器"""

    def __init__(self, keyword_path=None, domain_path=None):
        self.sensitive_keywords = self._load_keywords(keyword_path)
        self.suspicious_domains = self._load_domains(domain_path)
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=200, ngram_range=(1, 2), stop_words=None,
            token_pattern=r"(?u)\b\w+\b"
        )
        self._fitted = False

    def _load_keywords(self, path):
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return [line.strip() for line in f if line.strip()]
        return [
            "账户冻结","紧急通知","点击链接","验证身份","立即验证",
            "账户异常","系统升级","点击激活","填写信息","逾期",
            "自动放弃","银行卡信息","密码重置","安全提醒","异常登录",
            "暂停使用","恶意登录","重新绑定","安全升级",
        ]

    def _load_domains(self, path):
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return [line.strip() for line in f if line.strip()]
        return [
            "campus-verify.xyz","scholarship-info.top","campus-secure.xyz",
            "verify-info.xyz","ecard-activate.xyz","campus-health.top",
            "mail-update.xyz","security-info.top","jwch-review.xyz","id-update.info",
        ]

    def extract_keyword_count(self, text):
        """统计敏感关键词出现次数"""
        count = 0
        for kw in self.sensitive_keywords:
            count += text.count(kw)
        return count

    def extract_url_count(self, text):
        """统计邮件中的URL数量"""
        urls = re.findall(r"https?://[^\s，。、；：)]+", text)
        return len(urls)

    def check_suspicious_domain(self, text):
        """检查邮件中是否包含可疑域名"""
        for domain in self.suspicious_domains:
            if domain in text:
                return 1
        return 0

    def check_sender_mismatch(self, sender, body):
        """检查发件人域名与邮件内容中的域名是否匹配"""
        if not sender or "@" not in sender:
            return 0
        sender_domain = sender.split("@")[1].lower()
        domains_in_body = re.findall(r"https?://([^/\s]+)", body)
        for url_domain in domains_in_body:
            url_domain = url_domain.lower()
            if sender_domain not in url_domain and url_domain not in sender_domain:
                return 1
        return 0

    def extract_urgency_features(self, subject, body):
        """提取紧急性特征"""
        urgency_words = ["紧急","立即","马上","尽快","逾期","冻结","暂停","截止"]
        full_text = subject + body
        count = sum(1 for w in urgency_words if w in full_text)
        return count

    def extract_personal_info_request(self, text):
        """检测是否索要个人信息"""
        info_words = ["密码","账号","身份证","银行卡","验证码","账户","卡号"]
        return sum(1 for w in info_words if w in text)

    def extract_structural_features(self, email):
        """提取结构化特征"""
        subject = email.get("subject", "")
        body = email.get("body", "")
        sender = email.get("sender", "")
        full_text = subject + "\n" + body

        features = {
            "keyword_count": self.extract_keyword_count(full_text),
            "url_count": self.extract_url_count(full_text),
            "has_suspicious_domain": self.check_suspicious_domain(full_text),
            "sender_mismatch": self.check_sender_mismatch(sender, body),
            "urgency_score": self.extract_urgency_features(subject, body),
            "personal_info_request": self.extract_personal_info_request(full_text),
            "has_attachment": int(email.get("has_attachment", False)),
            "exclamation_count": full_text.count("！") + full_text.count("!"),
        }
        return features

    def fit_tfidf(self, texts):
        """训练TF-IDF向量化器"""
        self.tfidf_vectorizer.fit(texts)
        self._fitted = True

    def extract_tfidf_features(self, texts):
        """提取TF-IDF文本特征"""
        if not self._fitted:
            raise RuntimeError("请先调用 fit_tfidf() 训练向量化器")
        return self.tfidf_vectorizer.transform(texts).toarray()

    def extract_all(self, emails, fit_tfidf=True):
        """为邮件列表提取全部特征"""
        structural_features = []
        for email in emails:
            sf = self.extract_structural_features(email)
            structural_features.append([
                sf["keyword_count"], sf["url_count"],
                sf["has_suspicious_domain"], sf["sender_mismatch"],
                sf["urgency_score"], sf["personal_info_request"],
                sf["has_attachment"], sf["exclamation_count"],
            ])

        texts = [e["subject"] + "\n" + e["body"] for e in emails]

        if fit_tfidf:
            self.fit_tfidf(texts)

        tfidf_features = self.extract_tfidf_features(texts)
        struct_arr = np.array(structural_features)
        X = np.hstack([struct_arr, tfidf_features])
        return X

    def feature_names(self):
        """返回特征名称列表"""
        names = [
            "keyword_count", "url_count", "has_suspicious_domain",
            "sender_mismatch", "urgency_score", "personal_info_request",
            "has_attachment", "exclamation_count",
        ]
        if self._fitted:
            tfidf_names = self.tfidf_vectorizer.get_feature_names_out().tolist()
            names.extend(tfidf_names)
        return names
