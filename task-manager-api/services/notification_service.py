import logging
import smtplib
from email.message import EmailMessage

from utils.time import utcnow

logger = logging.getLogger(__name__)


class NotificationService:
    """Envia notificações por e-mail. Credenciais vêm da configuração (nunca do código).

    Com NOTIFICATIONS_ENABLED=false (padrão), apenas registra em log — evita chamadas
    SMTP bloqueantes durante requisições em desenvolvimento.
    """

    def __init__(self, settings):
        self.enabled = settings.NOTIFICATIONS_ENABLED
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD
        self.notifications = []  # histórico em memória desta instância (não é global)

    def send_email(self, to, subject, body):
        if not self.enabled:
            logger.info("Notificação (desabilitada) para %s: %s", to, subject)
            return False
        message = EmailMessage()
        message['Subject'], message['From'], message['To'] = subject, self.user, to
        message.set_content(body)
        try:
            with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(message)
            logger.info("Email enviado para %s", to)
            return True
        except (smtplib.SMTPException, OSError):
            logger.exception("Erro ao enviar email para %s", to)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f"Prioridade: {task.priority}\nStatus: {task.status}")
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned', 'user_id': user.id, 'task_id': task.id, 'timestamp': utcnow(),
        })

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        return [n for n in self.notifications if n['user_id'] == user_id]
