from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from agent.state import FinanceAgentState
from agent.nodes import sanitize_node, rewrite_query_node, secure_retrieve_node, secure_generate_node

def build_finance_agent():
    workflow = StateGraph(FinanceAgentState)

    workflow.add_node("sanitize_input", sanitize_node)
    workflow.add_node("rewrite_query", rewrite_query_node) # 🌟 插入重写节点
    workflow.add_node("retrieve_docs", secure_retrieve_node)
    workflow.add_node("generate_report", secure_generate_node)

    workflow.set_entry_point("sanitize_input")
    workflow.add_edge("sanitize_input", "rewrite_query")   # 脱敏 -> 重写
    workflow.add_edge("rewrite_query", "retrieve_docs")    # 重写 -> 检索
    workflow.add_edge("retrieve_docs", "generate_report")  # 检索 -> 生成
    workflow.add_edge("generate_report", END)

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)