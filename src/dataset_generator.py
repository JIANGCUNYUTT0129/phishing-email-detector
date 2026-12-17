# -*- coding: utf-8 -*-
"""数据集生成模块 - 构造面向校园场景的钓鱼邮件与正常邮件样本集"""

import json, random, csv, os
random.seed(42)

def generate_normal_emails(count=200):
    subjects_normal = [
        "关于本学期课程调整的通知", "第12周作业提交提醒",
        "ACM 社团招新公告", "图书馆周末开放时间变更",
        "助教招聘面试安排", "毕业论文答辩分组表",
        "校运会报名截止提醒", "校园卡充值优惠活动",
        "学术讲座：深度学习在NLP中的应用", "暑期社会实践动员会通知",
    ]
    bodies_normal = [
        "各位同学好，\n\n本学期《数据结构》课程第12周作业已发布在教学平台上，请同学们在周五前完成提交。如有疑问，请与助教联系。\n\n教学办",
        "各位同学，\n\nACM 程序设计社团将于本周六下午2点在主楼A301举行招新宣讲会，欢迎对算法竞赛感兴趣的同学前来参加。\n\nACM 社团",
        "通知：\n\n图书馆自下周一起，周末开放时间调整为 8:00-22:00，请同学们相互转告。\n\n图书馆办公室",
        "各位同学：\n\n助教招聘工作已启动，请有意向的同学在本周三前将简历发送至助教邮箱，面试时间另行通知。\n\n计算机学院教学办",
        "各位毕业班同学：\n\n毕业论文答辩分组表已公布，请查看附件中的分组安排，并按时参加答辩。\n\n教务处",
        "大家好，\n\n校运会报名将于本周五截止，请各班级体育委员统计参赛名单并提交至学生会体育部。\n\n学生会体育部",
        "通知：\n\n校园卡充值优惠活动正在进行中，即日起至月底，通过校园APP充值满100元赠送5元。\n\n信息化中心",
        "学术讲座预告：\n\n主题：深度学习在自然语言处理中的前沿应用\n主讲人：张教授（北京大学）\n时间：周三下午3点\n地点：主楼报告厅\n欢迎参加！",
        "各位同学：\n\n暑期社会实践项目申报已开始，请有意参加的同学在6月10日前提交项目计划书。\n\n团委社会实践部",
        "关于调整《计算机网络》实验课时间的通知：\n\n因实验室资源冲突，原定周四下午的实验课调整至周五下午同一时间，请同学们注意。\n\n计算机学院",
    ]
    senders_normal = [
        "jiaowuchu@campus.edu.cn", "xueshenghui@campus.edu.cn",
        "tushuguan@campus.edu.cn", "jiaoxueban@campus.edu.cn",
        "tuanwei@campus.edu.cn", "信息化中心@campus.edu.cn",
        "ACM-club@campus.edu.cn", "jiaowu@campus.edu.cn",
        "教务处@campus.edu.cn", "计算机学院@campus.edu.cn",
    ]
    emails = []
    for i in range(count):
        idx = random.randint(0, len(subjects_normal) - 1)
        subject = subjects_normal[idx]
        body = bodies_normal[idx]
        if random.random() > 0.5:
            subject = subject + "（" + str(random.randint(1, 30)) + "号）"
        sender = senders_normal[random.randint(0, len(senders_normal) - 1)]
        has_attachment = random.random() < 0.3
        emails.append({
            "id": f"normal_{i:04d}", "subject": subject, "body": body,
            "sender": sender, "has_attachment": has_attachment,
            "urls": [], "label": 0
        })
    return emails

def generate_phishing_emails(count=200):
    subjects_phishing = [
        "【紧急通知】您的校园邮箱账户已被冻结，请立即验证",
        "【教务处】关于2026年奖学金发放的通知",
        "【系统消息】您的校园网账号存在异常登录",
        "关于核对2026届毕业生信息的通知",
        "【重要提醒】您的校园卡已被暂停使用",
        "校领导关于疫情防控的紧急通知",
        "【系统升级】请点击链接完成邮箱账户验证",
        "2026年国家助学金申请审核结果通知",
        "【教务系统】2025-2026学年成绩复核通知",
        "关于统一身份认证平台升级的通知",
    ]
    bodies_phishing = [
        "亲爱的用户：\n\n系统检测到您的校园邮箱账户存在异常登录行为，为保障您的账户安全，请立即点击下方链接验证您的身份信息，否则您的邮箱将在24小时内被冻结。\n\n验证链接：http://campus-edu.verify-info.xyz/check\n\n信息化中心",
        "各位同学：\n\n2026年度优秀学生奖学金评定工作已完成，请点击以下链接查看审核结果并填写收款账户信息。逾期未填写者视为自动放弃。\n\nhttp://jwch-check.scholarship-info.top/input\n\n教务处",
        "系统检测到您的校园网账号在异地登录，请及时验证身份。\n\n验证地址：http://campus-auth.security-update.xyz/login\n\n网络中心",
        "各位2026届毕业生：\n\n请点击链接核对您的毕业信息，如有误请在截止日期前完成修改。\n\nhttp://jwch.verify-info.xyz:8080/graduate\n\n学籍管理科",
        "【重要通知】\n\n您的校园卡因长期未使用已被暂停，请点击以下链接激活后正常使用。\n\nhttp://ecard-activate.xyz/campus\n\n信息化中心",
        "各位同学：\n\n接上级通知，当前疫情防控形势严峻，所有师生需在今日内点击链接填报个人健康信息。\n\nhttp://campus-health.top/checkin\n\n校疫情防控办公室",
        "尊敬的用户：\n\n校园邮箱系统将于近期升级，请确认您的账户信息以保留全部邮件数据。\n\nhttp://mail-update.campus-secure.xyz/confirm\n\n系统管理员",
        "恭喜您！\n\n您的国家助学金申请已通过初审，请点击链接补充银行卡信息以便发放助学金。\n\nhttp://scholarship-grant.security-info.top/pay\n\n学生资助中心",
        "通知：\n\n2025-2026学年第一学期成绩复核结果已公布，请点击链接查看复核详情。\n\nhttp://jwch-review.xyz/score\n\n教务处",
        "【系统公告】\n\n统一身份认证平台已完成安全升级，请所有师生在5天内点击以下链接重新绑定您的账号。\n\nhttp://id-update.campus-info.top/bind\n\n信息中心",
    ]
    phishing_senders = [
        "info@campus-verify.xyz", "noreply@scholarship-info.top",
        "service@campus-secure.xyz", "admin@verify-info.xyz",
        "support@ecard-activate.xyz", "notice@campus-health.top",
        "system@mail-update.xyz", "grant@security-info.top",
        "review@jwch-review.xyz", "admin@id-update.info",
    ]
    emails = []
    for i in range(count):
        idx = random.randint(0, len(subjects_phishing) - 1)
        subject = subjects_phishing[idx]
        body = bodies_phishing[idx]
        sender = phishing_senders[idx]
        urls = []
        for line in body.split("\n"):
            if "http" in line:
                for p in line.strip().split():
                    if p.startswith("http"):
                        urls.append(p.strip())
        has_attachment = random.random() < 0.2
        emails.append({
            "id": f"phish_{i:04d}", "subject": subject, "body": body,
            "sender": sender, "has_attachment": has_attachment,
            "urls": urls, "label": 1
        })
    return emails

def save_dataset(normal, phishing, output_dir):
    combined = normal + phishing
    random.shuffle(combined)
    json_path = os.path.join(output_dir, "phishing_dataset.json")
    csv_path = os.path.join(output_dir, "phishing_dataset.csv")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id","subject","body","sender","has_attachment","urls","label"])
        for item in combined:
            writer.writerow([item["id"], item["subject"], item["body"], item["sender"],
                int(item["has_attachment"]), "|".join(item["urls"]), item["label"]])
    print(f"样本总数: {len(combined)}, 正常: {len(normal)}, 钓鱼: {len(phishing)}")
    return combined

def save_domain_blacklist(output_dir):
    domains = ["campus-verify.xyz","scholarship-info.top","campus-secure.xyz",
        "verify-info.xyz","ecard-activate.xyz","campus-health.top",
        "mail-update.xyz","security-info.top","jwch-review.xyz","id-update.info",
        "secure-login.xyz","edu-check.info","campus-update.top","student-pay.xyz","verify-edu.top"]
    path = os.path.join(output_dir, "suspicious_domains.txt")
    with open(path, "w", encoding="utf-8") as f:
        for d in domains: f.write(d + "\n")
    print(f"可疑域名列表已保存至: {path}")

def save_sensitive_keywords(output_dir):
    keywords = ["账户冻结","紧急通知","点击链接","验证身份","立即验证",
        "账户异常","系统升级","点击激活","填写信息","逾期",
        "自动放弃","银行卡信息","密码重置","安全提醒","异常登录",
        "暂停使用","恶意登录","重新绑定","审查","安全升级"]
    path = os.path.join(output_dir, "sensitive_keywords.txt")
    with open(path, "w", encoding="utf-8") as f:
        for kw in keywords: f.write(kw + "\n")
    print(f"敏感关键词列表已保存至: {path}")

if __name__ == "__main__":
    output_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(output_dir, exist_ok=True)
    normal = generate_normal_emails(200)
    phishing = generate_phishing_emails(200)
    save_dataset(normal, phishing, output_dir)
    save_domain_blacklist(output_dir)
    save_sensitive_keywords(output_dir)
