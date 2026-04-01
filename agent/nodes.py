from agent.state import FinanceAgentState
from utils.text_sanitizer import TextSanitizer
from utils.logger_handler import logger
from rag.milvus_store import FinanceVectorStore
from model.factory import get_llm, load_prompt
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# 初始化全局服务
sanitizer = TextSanitizer()
vector_store = FinanceVectorStore()

def sanitize_node(state: FinanceAgentState):
    logger.info("\n--- [安全节点] 执行 PII 脱敏 ---")
    raw_q = state["original_question"]
    # 链式脱敏
    s_q = sanitizer.mask_finance_pii(raw_q)
    s_q = sanitizer.mask_specific_clients(s_q, ["王建国", "李华"])
    if raw_q != s_q:
        logger.warning(f"触发合规拦截！敏感信息已打码。")
    return {"sanitized_question": s_q}

def secure_retrieve_node(state: FinanceAgentState):
    logger.info("\n--- [检索节点] 执行 RBAC 隔离查询 ---")
    # 仅使用脱敏后的问题去检索，防止 Embedding 模型侧泄漏敏感信息
    docs = vector_store.secure_search(
        query=state["rewritten_question"], 
        dept=state["user_dept"]
    )
    # 如果没搜到，提供默认的合规回复提示
    if not docs:
        docs = ["系统中未检索到该客户在本部门权限下的相关风控记录。"]
    return {"documents": docs}


def rewrite_query_node(state: FinanceAgentState):
    """
    对话状态追踪 (DST) 核心节点：
    1. 提取当前提问中的新实体。
    2. 如果有代词，利用已有的实体将问题重写补全。
    """
    logger.info("[状态追踪] 正在解析实体并重写业务查询...")
    llm = get_llm(temperature=0) # 这里的逻辑必须严谨，所以温度设为0
    
    current_client = state.get("current_client", "")
    current_account = state.get("current_account", "")
    current_q = state["sanitized_question"]
    
    # 重写 Prompt
    system_prompt = f"""你是一个金融信息提取与问题重写专家。
    当前上下文状态：
    - 正在讨论的客户：{current_client if current_client else '无'}
    - 正在讨论的账号：{current_account if current_account else '无'}
    
    任务：
    1. 分析用户的最新提问，提取里面出现的新客户姓名或新账号，更新上下文。
    2. 如果用户的提问中包含代词（如“他”、“这笔钱”、“这个账户”），请使用上下文状态中的信息，将原问题重写为一个独立、完整、没有任何代词的句子。如果不需要重写，就保持原样。
    
    请严格按照以下格式输出你的分析结果，不要输出任何多余解释：
    [CLIENT]:提取到的客户姓名(如果没有新姓名且不需要更新，填原来的)
    [ACCOUNT]:提取到的账号(如果没有新账号且不需要更新，填原来的)
    [REWRITTEN]:重写后的完整查询句子
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"用户最新提问：{current_q}")
    ]
    
    response = llm.invoke(messages).content
    
    # 简单解析大模型的输出结构
    new_client = current_client
    new_account = current_account
    rewritten_q = current_q
    
    for line in response.split('\n'):
        if line.startswith("[CLIENT]:"):
            extracted = line.split(":", 1)[1].strip()
            if extracted and extracted != "无": new_client = extracted
        elif line.startswith("[ACCOUNT]:"):
            extracted = line.split(":", 1)[1].strip()
            if extracted and extracted != "无": new_account = extracted
        elif line.startswith("[REWRITTEN]:"):
            extracted = line.split(":", 1)[1].strip()
            if extracted: rewritten_q = extracted

    logger.info(f"   -> 更新后实体: 客户=[{new_client}], 账号=[{new_account}]")
    logger.info(f"   -> 重写后问题: {rewritten_q}")

    return {
        "current_client": new_client,
        "current_account": new_account,
        "rewritten_question": rewritten_q
    }


def secure_generate_node(state: FinanceAgentState):
    logger.info("\n--- [生成节点] 撰写合规审查报告 ---")
    llm = get_llm()
    system_prompt = load_prompt("prompts/risk_control.txt")
    
    docs_text = "\n\n".join(state["documents"])
    
    # 组装 System Prompt（包含背景和检索到的合规资料）
    messages = [
        SystemMessage(content=f"{system_prompt}\n\n内部参考资料：\n{docs_text}")
    ]
    
    # 将之前的聊天历史拼接进来
    if "chat_history" in state and state["chat_history"]:
        messages.extend(state["chat_history"])
        
    # 加上用户当前的最新提问
    current_question = f"业务查询：{state['rewritten_question']}"
    messages.append(HumanMessage(content=current_question))
    
    # 4. 呼叫大模型
    res = llm.invoke(messages)
    
    # 返回生成的文本，把这一轮的问答追加进记忆中
    return {
        "generation": res.content,
        "chat_history": [
            HumanMessage(content=state['rewritten_question']), 
            AIMessage(content=res.content)
        ]
    }