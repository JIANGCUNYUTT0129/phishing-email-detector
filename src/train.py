# -*- coding: utf-8 -*-
"""模型训练模块 - 使用朴素贝叶斯和逻辑回归进行训练与交叉验证"""

import os
import joblib
import numpy as np
from sklearn.model_selection import cross_val_score, train_test_split, cross_val_predict
from sklearn.naive_bayes import MultinomialNB, GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

class PhishingModelTrainer:
    """钓鱼邮件检测模型训练器"""

    def __init__(self):
        self.models = {}
        self.best_model = None
        self.best_model_name = None
        self.results = {}

    def train_naive_bayes(self, X, y):
        """训练朴素贝叶斯分类器"""
        # 处理非负输入
        if np.any(X < 0):
            clf = GaussianNB()
        else:
            clf = MultinomialNB(alpha=0.5)
        clf.fit(X, y)
        self.models["NaiveBayes"] = clf
        return clf

    def train_logistic_regression(self, X, y):
        """训练逻辑回归分类器"""
        clf = LogisticRegression(max_iter=1000, C=1.0, random_state=42)
        clf.fit(X, y)
        self.models["LogisticRegression"] = clf
        return clf

    def train_all(self, X, y):
        """训练所有模型"""
        self.train_naive_bayes(X, y)
        self.train_logistic_regression(X, y)
        return self.models

    def evaluate_model(self, model, X_test, y_test):
        """评估单个模型"""
        y_pred = model.predict(X_test)
        return {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred, zero_division=0),
            "recall": recall_score(y_test, y_pred, zero_division=0),
            "f1": f1_score(y_test, y_pred, zero_division=0),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        }

    def cross_validate(self, model, X, y, cv=5):
        """交叉验证"""
        scores = {
            "accuracy": cross_val_score(model, X, y, cv=cv, scoring="accuracy").mean(),
            "precision": cross_val_score(model, X, y, cv=cv, scoring="precision").mean(),
            "recall": cross_val_score(model, X, y, cv=cv, scoring="recall").mean(),
            "f1": cross_val_score(model, X, y, cv=cv, scoring="f1").mean(),
        }
        return scores

    def train_and_evaluate(self, X, y, test_size=0.2, cv=5):
        """完整的训练、评估与交叉验证流程"""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        self.train_all(X_train, y_train)

        for name, model in self.models.items():
            test_results = self.evaluate_model(model, X_test, y_test)
            cv_results = self.cross_validate(model, X_train, y_train, cv=cv)
            self.results[name] = {
                "test": test_results,
                "cross_validation": cv_results,
            }
            print(f"\n=== {name} ===")
            print(f"测试集 - 准确率: {test_results['accuracy']:.4f}, "
                  f"精确率: {test_results['precision']:.4f}, "
                  f"召回率: {test_results['recall']:.4f}, "
                  f"F1: {test_results['f1']:.4f}")
            print(f"混淆矩阵:\n{np.array(test_results['confusion_matrix'])}")
            print(f"交叉验证(5折) - 准确率: {cv_results['accuracy']:.4f}, "
                  f"精确率: {cv_results['precision']:.4f}, "
                  f"召回率: {cv_results['recall']:.4f}, "
                  f"F1: {cv_results['f1']:.4f}")

        # 选最佳模型
        best_f1 = -1
        for name, res in self.results.items():
            if res["test"]["f1"] > best_f1:
                best_f1 = res["test"]["f1"]
                self.best_model = self.models[name]
                self.best_model_name = name

        print(f"\n最佳模型: {self.best_model_name} (F1={best_f1:.4f})")
        return self.results

    def save_model(self, model_dir, name="phishing_model.joblib"):
        """保存模型和特征提取器"""
        os.makedirs(model_dir, exist_ok=True)
        path = os.path.join(model_dir, name)
        joblib.dump({
            "model": self.best_model,
            "model_name": self.best_model_name,
            "results": self.results,
        }, path)
        print(f"模型已保存至: {path}")
        return path
