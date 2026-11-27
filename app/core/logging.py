import logging
import sys

from app.core.request_context import get_trace_id, get_user_id

# 它会给每条日志自动加上trace_id,user_id,执行请求和执行用户id
class RequestContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.trace_id = get_trace_id()
        record.user_id = get_user_id()
        return True

# 初始化日志
def setup_logging():
    # 拿到根日志器
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    # 清空旧的输出器，防止重复打印日志（重复 handler 会一条日志输出多次）
    logger.handlers.clear()
    # StreamHandler(sys.stdout)`：输出到控制台（标准输出，就是终端）
    handler = logging.StreamHandler(sys.stdout)
    # 定义日志长什么样，`%(xxx)s` 就是取日志 record 里的属性
    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | %(levelname)s | "
            "trace_id=%(trace_id)s | user_id=%(user_id)s | "
            "%(name)s:%(lineno)d | %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler.setFormatter(formatter)
    # 给这个输出通道挂上我们上面写的过滤器
    handler.addFilter(RequestContextFilter())
    # 把这个输出通道注册到根日志
    logger.addHandler(handler)

# 每个模块都可以通过它拿到 logger日志
def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)