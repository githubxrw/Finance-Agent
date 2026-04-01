import json
import random
import os

def generate_finance_data(num_records=1200):
    """生成包含隐私信息和部门标签的模拟金融数据"""
    
    print(f"🚀 开始生成 {num_records} 条企业级金融模拟数据...")
    
    # 百家姓与常见名，用于拼接客户姓名
    surnames = ["赵", "钱", "孙", "李", "周", "吴", "郑", "王", "冯", "陈", "褚", "卫", "蒋", "沈", "韩", "杨"]
    names = ["建国", "华", "伟", "芳", "娜", "敏", "静", "强", "磊", "洋", "艳", "杰", "娟", "涛", "明", "超", "秀英"]
    
    # 获取当前脚本文件所在的绝对目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.abspath(os.path.join(script_dir, "..", "data"))
    
    os.makedirs(data_dir, exist_ok=True)
    
    # 最终的文件绝对路径
    output_file = os.path.join(data_dir, "finance_corpus.json")
    
    data_pool = []
    
    # 三个部门的占比分配
    depts = ["RiskControl", "WealthManagement", "CustomerService"]
    
    for i in range(num_records):
        dept = random.choice(depts)
        
        # 随机生成敏感信息
        client_name = random.choice(surnames) + random.choice(names)
        # 模拟 18 位身份证
        id_card = f"{random.randint(110000, 650000)}{random.randint(1960, 2005)}{random.randint(10, 12):02d}{random.randint(10, 28):02d}{random.randint(1000, 9999)}"
        # 模拟 16-19 位银行卡号
        bank_account = f"622202{random.randint(1000000000, 999999999999)}"
        # 模拟 11 位手机号
        phone = f"1{random.choice(['3','5','7','8','9'])}{random.randint(100000000, 999999999)}"
        金额 = random.randint(10, 5000) * 10000
        
        # 根据不同部门套用不同的业务模板
        if dept == "RiskControl":
            templates = [
                f"【AML反洗钱警报】客户{client_name}（身份证号：{id_card}，卡号：{bank_account}）近期频繁向境外账户进行分散转账，累计金额达 {金额} 元，涉嫌规避外汇管制，触发L3级警报。",
                f"【风控审查记录】系统检测到客户{client_name}（手机尾号 {phone[-4:]}）的账户（{bank_account}）在深夜存在异常的高频交易行为，建议冻结账户并要求提供资金来源证明。",
                f"【信贷违约风险】借款人{client_name}（身份证号：{id_card}）的多笔企业贷款出现逾期，其实际控制的空壳公司存在资产转移嫌疑，建议立即启动诉前保全程序。"
            ]
        elif dept == "WealthManagement":
            templates = [
                f"【财富管理周报】VIP客户{client_name}先生（联系电话：{phone}）的家族信托基金本季度表现优异。已向其卡号 {bank_account} 汇入当期分红 {金额} 元。",
                f"【大类资产配置建议】针对高净值客户{client_name}（身份证号：{id_card}），鉴于其强烈的避险需求，理财经理建议减持新兴市场股票，增持美元债，预计调仓规模为 {金额} 元。",
                f"【私募认购确认】确认客户{client_name}已成功认购 '量化对冲精选3号' 私募基金产品，认购资金从其尾号 {bank_account[-4:]} 的账户扣划完毕。"
            ]
        else: # CustomerService
            templates = [
                f"【客服工单-投诉处理】客户{client_name}（手机：{phone}）致电投诉其信用卡（卡号：{bank_account}）存在一笔 {金额/10000} 万元的异地盗刷记录，客服已加急处理挂失并提交拒付。",
                f"【客服工单-信息变更】接听客户{client_name}（身份证号：{id_card}）来电，协助其完成了预留手机号的变更审核，新绑定手机为 {phone}。",
                f"【客服工单-年费豁免】客户{client_name}因未达到刷卡次数扣除了高端白金卡年费，经沟通，客服人员已为其申请了特殊豁免，款项将原路退回至卡号 {bank_account}。"
            ]
            
        text = random.choice(templates)
        
        data_pool.append({
            "id": i + 1,
            "text": text,
            "dept": dept
        })
        
    # 写入 JSON 文件
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data_pool, f, ensure_ascii=False, indent=2)
        
    print(f"数据生成完毕！已成功保存至 {os.path.abspath(output_file)}")

if __name__ == "__main__":
    generate_finance_data(12000)