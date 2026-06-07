import logging
import socket
import nacos
from config import NACOS_SERVER, NACOS_NAMESPACE, NACOS_GROUP, AGENT_SERVICE_NAME, AGENT_HOST, AGENT_PORT

logger = logging.getLogger(__name__)


def register_to_nacos():
    """Register mall-agent service with Nacos for service discovery."""
    server_addr = NACOS_SERVER
    namespace = NACOS_NAMESPACE or ""

    client = nacos.NacosClient(server_addr, namespace=namespace)

    try:
        host = AGENT_HOST
        if host in ("0.0.0.0", "127.0.0.1", "localhost"):
            host = socket.gethostbyname(socket.gethostname())

        client.add_naming_instance(
            service_name=AGENT_SERVICE_NAME,
            ip=host,
            port=AGENT_PORT,
            group_name=NACOS_GROUP if NACOS_GROUP != "DEFAULT_GROUP" else None,
        )
        logger.info(f"Registered {AGENT_SERVICE_NAME} at {host}:{AGENT_PORT} with Nacos ({server_addr})")
    except Exception as e:
        logger.warning(f"Nacos registration failed (non-fatal): {e}")


def deregister_from_nacos():
    """Remove mall-agent service registration from Nacos on shutdown."""
    server_addr = NACOS_SERVER
    namespace = NACOS_NAMESPACE or ""

    client = nacos.NacosClient(server_addr, namespace=namespace)

    try:
        host = AGENT_HOST
        if host in ("0.0.0.0", "127.0.0.1", "localhost"):
            host = socket.gethostbyname(socket.gethostname())

        client.remove_naming_instance(
            service_name=AGENT_SERVICE_NAME,
            ip=host,
            port=AGENT_PORT,
            group_name=NACOS_GROUP if NACOS_GROUP != "DEFAULT_GROUP" else None,
        )
        logger.info(f"Deregistered {AGENT_SERVICE_NAME} from Nacos")
    except Exception as e:
        logger.warning(f"Nacos deregistration failed: {e}")
