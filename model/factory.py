import os
import yaml
from dotenv import load_dotenv

load_dotenv()

def load_config():
    with open("config/settings.yml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def get_llm():
    config = load_config()
    mode = config["llm"]["mode"]
    temp = config["llm"]["temperature"]
    
    if mode == "api":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=config["llm"]["model_name"], 
            temperature=temp, 
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            api_key=os.environ.get("OPENAI_API_KEY") 
        )
    elif mode == "local":
        from langchain_community.chat_models import ChatOllama
        return ChatOllama(model="qwen2.5:7b", temperature=temp)
    else:
        raise ValueError("Unsupported LLM mode in config.")

# 👇 这是刚刚漏掉，现在补充上去的新函数 👇
def load_prompt(file_path):
    """
    从本地加载纯文本提示词文件
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()