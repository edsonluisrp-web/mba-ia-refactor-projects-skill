"""Notificações (simuladas via log). Isolado para ser trocado por e-mail/SMS/push reais."""
import logging

logger = logging.getLogger("notifications")


class NotificationService:
    def pedido_criado(self, pedido_id, usuario_id):
        logger.info("EMAIL: Pedido %s criado para usuario %s", pedido_id, usuario_id)
        logger.info("SMS: Seu pedido foi recebido!")
        logger.info("PUSH: Novo pedido recebido pelo sistema")

    def pedido_aprovado(self, pedido_id):
        logger.info("Pedido %s foi aprovado! Preparar envio.", pedido_id)

    def pedido_cancelado(self, pedido_id):
        logger.info("Pedido %s cancelado. Estoque devolvido.", pedido_id)
