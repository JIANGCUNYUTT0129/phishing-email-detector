# -*- coding: utf-8 -*-
"""train_pipeline - 加载数据、提取特征、训练模型、保存结果"""

import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import FeatureExtractor
from train import PhishingModelTrainer
from evaluate import plot_confusion_matrix, plot_feature_importance, generate_report_json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
OUTPUT_DIR = os.path.join(BASE_DIR, "demo_screenshots")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def main():
    print("=" * 60)
    print("   校园网络钓鱼邮件检测 - 训练流水线")
    print("=" * 60)

    dataset_path = os.path.join(DATA_DIR, "phishing_dataset.json")
    with open(dataset_path, "r", encoding="utf-8") as f:
        emails = json.load(f)
    n_total = len(emails)
    n_normal = sum(1 for e in emails if e["label"] == 0)
    n_phish = sum(1 for e in emails if e["label"] == 1)
    print(f"\n数据集加载完成，共 {n_total} 封邮件")
    print(f"正常邮件: {n_normal}，钓鱼邮件: {n_phish}")

    print("\n--- 特征提取 ---")
    kw_path = os.path.join(DATA_DIR, "sensitive_keywords.txt")
    dm_path = os.path.join(DATA_DIR, "suspicious_domains.txt")
    extractor = FeatureExtractor(kw_path, dm_path)
    X = extractor.extract_all(emails, fit_tfidf=True)
    y = [e["label"] for e in emails]
    print(f"特征维度: {X.shape}")

    print("\n--- 模型训练与评估 ---")
    trainer = PhishingModelTrainer()
    results = trainer.train_and_evaluate(X, y, test_size=0.2, cv=5)
    trainer.save_model(MODEL_DIR)

    print("\n--- 生成评估图表 ---")
    for name, res in results.items():
        cm = np.array(res["test"]["confusion_matrix"])
        sp = os.path.join(OUTPUT_DIR, f"confusion_matrix_{name}.png")
        plot_confusion_matrix(cm, ["正常邮件", "钓鱼邮件"], sp)

    if "LogisticRegression" in trainer.models:
        lr = trainer.models["LogisticRegression"]
        fn = extractor.feature_names()
        imp = np.abs(lr.coef_[0])
        sp = os.path.join(OUTPUT_DIR, "feature_importance.png")
        plot_feature_importance(fn, imp, top_n=15, save_path=sp)

    report_path = os.path.join(OUTPUT_DIR, "evaluation_report.json")
    generate_report_json(results, report_path)

    print("\n" + "=" * 60)
    print("   训练流水线完成！")
    print(f"   模型保存至: {MODEL_DIR}")
    print(f"   图表保存至: {OUTPUT_DIR}")
    print("=" * 60)

if __name__ == "__main__":
    main()
