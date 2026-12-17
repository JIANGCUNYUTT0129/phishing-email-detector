# -*- coding: utf-8 -*-
"""评估与可视化模块 - 生成评估报告与混淆矩阵图表"""

import os
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def plot_confusion_matrix(cm, labels, save_path):
    """绘制混淆矩阵"""
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.set_title("混淆矩阵 (Confusion Matrix)", fontsize=14, pad=15)
    ax.set_xlabel("预测标签", fontsize=12)
    ax.set_ylabel("真实标签", fontsize=12)
    tick_marks = np.arange(len(labels))
    ax.set_xticks(tick_marks)
    ax.set_yticks(tick_marks)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_yticklabels(labels, fontsize=11)

    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, format(cm[i, j], "d"),
                    ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "black",
                    fontsize=14)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"混淆矩阵已保存至: {save_path}")


def plot_feature_importance(feature_names, importance_values, top_n=15, save_path=None):
    """绘制特征重要性（条形图）"""
    if importance_values is None:
        print("特征重要性不可用")
        return

    indices = np.argsort(importance_values)[-top_n:]
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(indices)))
    ax.barh(range(len(indices)), importance_values[indices], color=colors)
    ax.set_yticks(range(len(indices)))
    ax.set_yticklabels([feature_names[i] for i in indices], fontsize=10)
    ax.set_xlabel("特征重要性 (系数绝对值)", fontsize=12)
    ax.set_title("Top 特征重要性", fontsize=14, pad=15)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"特征重要性图已保存至: {save_path}")
    plt.close(fig)


def plot_roc_curve(fpr, tpr, auc_score, save_path):
    """绘制ROC曲线"""
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.plot(fpr, tpr, "b-", linewidth=2, label=f"ROC (AUC={auc_score:.3f})")
    ax.plot([0, 1], [0, 1], "k--", alpha=0.5)
    ax.set_xlabel("假正率 (FPR)", fontsize=12)
    ax.set_ylabel("真正率 (TPR)", fontsize=12)
    ax.set_title("ROC 曲线", fontsize=14, pad=15)
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"ROC曲线已保存至: {save_path}")


def generate_report_json(results, save_path):
    """生成评估报告的JSON文件"""
    report = {
        "model_comparison": {},
        "best_model": None,
        "best_f1": 0,
    }
    for name, res in results.items():
        report["model_comparison"][name] = {
            "test_accuracy": res["test"]["accuracy"],
            "test_precision": res["test"]["precision"],
            "test_recall": res["test"]["recall"],
            "test_f1": res["test"]["f1"],
            "cv_accuracy": res["cross_validation"]["accuracy"],
            "cv_precision": res["cross_validation"]["precision"],
            "cv_recall": res["cross_validation"]["recall"],
            "cv_f1": res["cross_validation"]["f1"],
        }
        if res["test"]["f1"] > report["best_f1"]:
            report["best_f1"] = res["test"]["f1"]
            report["best_model"] = name

    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"评估报告已保存至: {save_path}")
    return report
