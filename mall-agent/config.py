import os
from dotenv import load_dotenv

load_dotenv()

# LLM config
LLM_API_KEY = os.getenv("LLM_API_KEY", "sk-your-api-key")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "30"))

# Service URLs (through Gateway or direct)
GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:8201")
MALL_SEARCH_URL = os.getenv("MALL_SEARCH_URL", GATEWAY_URL)
MALL_PORTAL_URL = os.getenv("MALL_PORTAL_URL", GATEWAY_URL)

# Service paths
SEARCH_PATH = "/mall-search/esProduct"
PORTAL_MEMBER_PATH = "/mall-portal/member"
PORTAL_HOME_PATH = "/mall-portal/home"

# Agent config
AGENT_PORT = int(os.getenv("AGENT_PORT", "8501"))
AGENT_SERVICE_NAME = os.getenv("AGENT_SERVICE_NAME", "mall-agent")
AGENT_HOST = os.getenv("AGENT_HOST", "127.0.0.1")

# MySQL config (direct connection, bypasses Gateway)
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "mall")

# Data source: "auto" = try MySQL then fallback to sample, "mysql" = MySQL only, "sample" = built-in only
DATA_SOURCE = os.getenv("DATA_SOURCE", "auto")

# Nacos config (optional, for service registration)
NACOS_ENABLED = os.getenv("NACOS_ENABLED", "false").lower() == "true"
NACOS_SERVER = os.getenv("NACOS_SERVER", "localhost:8848")
NACOS_NAMESPACE = os.getenv("NACOS_NAMESPACE", "")
NACOS_GROUP = os.getenv("NACOS_GROUP", "DEFAULT_GROUP")
