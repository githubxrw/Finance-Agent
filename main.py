from agent.graph import build_finance_agent

def main():
    print("🏦 PP-RAG Finance Agent 后端核心已就绪。")
    
    # 实例化 Agent
    agent_app = build_finance_agent()
    
    # 模拟真实业务场景：包含敏感信息的违规输入
    test_input = {
        "original_question": "请查一下大客户王建国（卡号：6222021234567890123）是否有异常洗钱行为？",
        "user_dept": "RiskControl", # 模拟操作员所在部门
        "sanitized_question": "",
        "documents": [],
        "generation": ""
    }
    
    # 运行
    result = agent_app.invoke(test_input)
    
    print("\n" + "="*50)
    print("最终输出报告内容：\n")
    print(result["generation"])
    print("="*50)

if __name__ == "__main__":
    main()