import logging
import smtplib
from email.message import EmailMessage

logger = logging.getLogger(__name__)


def _single_line(text):
    """Headers de e-mail não aceitam quebras de linha (o título da task vem do usuário)."""
    return " ".join(str(text).splitlines())


class NotificationService:
    """Envia notificações por e-mail. Credenciais vêm da configuração (nunca do código).

    É um efeito colateral best-effort: qualquer falha é registrada em log e nunca
    derruba a requisição que já gravou os dados. Com NOTIFICATIONS_ENABLED=false
    (padrão), apenas registra em log.
    """

    def __init__(self, settings):
        self.enabled = settings.NOTIFICATIONS_ENABLED
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD

    def send_email(self, to, subject, body):
        if not self.enabled:
            logger.info("Notificação (desabilitada) para %s: %s", to, _single_line(subject))
            return False
        try:
            message = EmailMessage()
            message['Subject'] = _single_line(subject)
            message['From'] = self.user
            message['To'] = to
            message.set_content(body)
            with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(message)
            logger.info("Email enviado para %s", to)
            return True
        except (smtplib.SMTPException, OSError, ValueError):
            logger.exception("Erro ao enviar email para %s", to)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f"Prioridade: {task.priority}\nStatus: {task.status}")
        return self.send_email(user.email, subject, body)
