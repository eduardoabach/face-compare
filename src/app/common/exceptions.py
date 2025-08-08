class AppException(Exception):
    def __init__(self, code=500, message='erro desconhecido'):
        self.code = code
        self.message = message

class AppAuthenticationError(AppException):
    def __init__(self, code=401, message='Erro de autenticação'):
        super().__init__(code, message)