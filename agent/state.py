from typing import List, TypedDict

class FinanceAgentState(TypedDict):
    """
    定义在 LangGraph 节点间流转的状态字典。
    """
    original_question: str   # 用户的原始提问（包含隐私数据）
    sanitized_question: str  # 脱敏后的安全提问
    user_dept: str           # 用户所属部门（用于 RBAC 权限过滤）
    documents: List[str]     # 检索到的合规文献片段
    generation: str          # 最终生成的审查报告内容

    # 对话状态追踪 (DST) 核心变量
    current_client: str         # 当前讨论的客户姓名
    current_account: str        # 当前讨论的银行卡号（如："[BANK_ACCOUNT_REDACTED]"）
    rewritten_question: str     # 重写后完美的、无代词的检索词