import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(name="PP-RAG"):
    """
    日志记录器，支持控制台和文件双向输出，并按大小自动滚动切割。
    """
    # 确保日志存储目录存在
    log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
    os.makedirs(log_dir, exist_ok=True)
    
    logger = logging.getLogger(name)
    
    # 避免重复绑定 Handler 导致日志打印多次
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # 定义日志格式
        formatter = logging.Formatter(
            fmt="[%(asctime)s] [%(levelname)-7s] [%(filename)s:%(lineno)d] - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # 控制台输出处理器 (Console)
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 文件输出处理器 (File) - 单个文件最大 5MB，最多保留 3 个备份
        log_file = os.path.join(log_dir, "agent_runtime.log")
        file_handler = RotatingFileHandler(
            filename=log_file, 
            maxBytes=5 * 1024 * 1024, 
            backupCount=3, 
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
    return logger

logger = setup_logger()