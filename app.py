import streamlit as st
import time
import traceback
from utils.logger_handler import logger
from agent.graph import build_finance_agent


# 1. 页面全局配置
st.set_page_config(
    page_title="PP-RAG 风控审查系统",
    page_icon="🏦",
    layout="centered"
)

st.title("🏦 PP-RAG 企业级风控审查 Agent")
st.markdown("基于 **LangGraph** 状态机与 **Milvus** 向量隔离的隐私安全检索增强架构 (Privacy-Preserving RAG)")

# 2. 初始化全局状态 (Session State)
if "agent_app" not in st.session_state:
    with st.spinner("正在初始化 PP-RAG 核心引擎与底层防线..."):
        st.session_state.agent_app = build_finance_agent()

# 初始化聊天历史记录
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "您好，我是企业合规风控 Agent。请问您需要审查哪位客户或哪笔交易的风险情况？"}
    ]

# 3. 侧边栏：模拟 RBAC 权限控制台
with st.sidebar:
    st.header("⚙️ 权限与合规控制台")
    st.info("当前处于【合规审计模式】，支持超级管理员动态接管部门权限，以测试底层数据隔离网闸。")
    
    # 模拟用户登录身份切换
    current_dept = st.selectbox(
        "切换当前操作员所在部门 (RBAC 演示)",
        options=["RiskControl", "WealthManagement", "CustomerService"],
        index=0,
        help="不同的部门在 Milvus 底层将被强制隔离，只能检索到对应权限的数据。"
    )
    
    st.divider()
    st.markdown("### 🛡️ 激活的合规防线")
    st.checkbox("PII 实体识别与正则脱敏", value=True, disabled=True)
    st.checkbox("Milvus 物理分区隔离", value=True, disabled=True)
    st.checkbox("DST 意图重写与无代词化", value=True, disabled=True)

# 4. 渲染历史聊天记录
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. 处理用户输入与 Agent 流转
if prompt := st.chat_input("请输入带有敏感信息的审查请求（例如：查一下王建国 尾号6222的账单）..."):
    # 将用户提问展示在界面上并加入历史记录
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 唤醒 Agent 进行处理
    with st.chat_message("assistant"):
        # 1. 设置系统流转状态指示器 (这能极大提升高级感)
        with st.status("Agent 正在执行合规审查流...", expanded=True) as status:
            st.write(f"👤 当前授权部门: **{current_dept}**")
            
            # 2. 组装初始记忆本
            initial_state = {
                "original_question": prompt, 
                "sanitized_question": "", 
                "user_dept": current_dept, 
                "documents": [], 
                "generation": ""
            }
            
            # 3. 调用 LangGraph 引擎执行
            try:
                # 记录开始时间
                start_time = time.time()
                logger.info(f"接收到用户查询，授权部门: {current_dept}")
                
                # 生成或获取一个固定的会话 ID，这样记忆才会连贯
                if "thread_id" not in st.session_state:
                    import uuid
                    st.session_state.thread_id = str(uuid.uuid4())

                # 配置给 LangGraph 的运行参数
                config = {"configurable": {"thread_id": st.session_state.thread_id}}


                final_state = st.session_state.agent_app.invoke(initial_state, config=config)
                
                # 提取中间脱敏结果 (展示给面试官看)
                sanitized_q = final_state.get("sanitized_question", "处理失败")
                retrieved_docs = final_state.get("documents", [])

                logger.info(f"脱敏完成，原始问题: {prompt} -> 脱敏后: {sanitized_q}")
                logger.info(f"底层检索完成，命中 {len(retrieved_docs)} 条合规记录")
                
                
                # 记录结束时间
                cost_time = time.time() - start_time
                status.update(label=f"审查流转完成 (耗时 {cost_time:.2f} 秒)！", state="complete", expanded=False)
                
            except Exception as e:
                error_details = traceback.format_exc()
                logger.error(f"Agent 运行遭遇毁灭性异常：\n{error_details}")

                status.update(label="系统异常拦截", state="error")
                st.error(f"引擎执行错误: {str(e)}")
                final_state = {"generation": "系统发生底层异常，请联系负责人。"}

        # 4. 将 Agent 最终撰写的报告打字机般输出
        report_content = final_state["generation"]
        
        # 模拟打字机效果 (显得大模型正在实时思考)
        message_placeholder = st.empty()
        full_response = ""
        for chunk in report_content.split():
            full_response += chunk + " "
            time.sleep(0.05)
            # 添加闪烁光标效果
            message_placeholder.markdown(full_response + "▌")
        
        # 移除光标，显示最终完整文本
        message_placeholder.markdown(full_response)
        
        # 将回答保存到历史记录
        st.session_state.messages.append({"role": "assistant", "content": report_content})