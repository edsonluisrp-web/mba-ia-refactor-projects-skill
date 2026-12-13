import hmac
import logging

from werkzeug.security import check_password_hash, generate_password_hash

from src.utils.constants import TIPO_USUARIO_PADRAO
from src.utils.errors import NotFoundError, UnauthorizedError

logger = logging.getLogger(__name__)

_HASH_PREFIXES = ("scrypt:", "pbkdf2:")


class UsuarioService:
    def __init__(self, usuario_model):
        self.usuarios = usuario_model

    def listar(self):
        return self.usuarios.listar()

    def obter(self, usuario_id):
        usuario = self.usuarios.buscar_por_id(usuario_id)
        if usuario is None:
            raise NotFoundError("Usuário não encontrado")
        return usuario

    def criar(self, nome, email, senha, tipo=TIPO_USUARIO_PADRAO):
        usuario_id = self.usuarios.criar(nome, email, generate_password_hash(senha), tipo)
        logger.info("Usuário criado: id=%s", usuario_id)
        return usuario_id

    def autenticar(self, email, senha):
        registro = self.usuarios.buscar_credenciais_por_email(email)
        if registro is None or not self._senha_confere(registro, senha):
            logger.info("Falha de login")
            raise UnauthorizedError("Email ou senha inválidos")
        logger.info("Login bem-sucedido: id=%s", registro["id"])
        return {"id": registro["id"], "nome": registro["nome"], "email": registro["email"], "tipo": registro["tipo"]}

    def _senha_confere(self, registro, senha):
        armazenada = registro["senha"] or ""
        if armazenada.startswith(_HASH_PREFIXES):
            return check_password_hash(armazenada, senha)
        # Registro legado em texto puro (bancos criados antes da refatoração):
        # compara em tempo constante e migra para hash no primeiro login válido.
        if hmac.compare_digest(armazenada.encode(), senha.encode()):
            self.usuarios.atualizar_senha_hash(registro["id"], generate_password_hash(senha))
            return True
        return False
