
import uuid
from contextlib import suppress
from flask import Flask, g, jsonify, request

from werkzeug.exceptions import NotFound
from app.common.exceptions import AppException
from app.common.app_logger import AppLogger
from app.config import Config

logger = AppLogger().get_logger()

def create_app():
    logger.info("Iniciando sistema")

    app = Flask(__name__)

    with app.app_context():

        from app.blueprints.core import core_bp
        from app.blueprints.ui import ui_bp
        from app.blueprints.api import api_bp

        app.config.from_object(Config)

        app.register_blueprint(core_bp)
        app.register_blueprint(ui_bp, url_prefix='/ui')
        app.register_blueprint(api_bp, url_prefix='/api')

        register_error_handlers(app)
        register_core_handlers(app)

        return app


def register_core_handlers(app):
    @app.before_request
    def app_before_request():
        logger.debug('Before request iniciado')
        
        uid = uuid.uuid4()
        g.qtm_request_id = uid
        g.transaction_id = uid
        logger.bind(transaction_id=f'{uid}')

        logger.info(
            f'Receiving request in route {request.path}',
            ip_servidor=request.remote_addr,
            ip_cliente=request.environ['REMOTE_ADDR'],
            request_route=request.path,
            request_method=request.method, request_args=request.args
        )
        logger.debug(
            f'Receiving request data body in route {request.path}', request_route=request.path,
            request_method=request.method, request_args=request.args,
            request_body=(
                hasattr(request, 'data')
                and request.data
                and request.data.strip()
                if request.data else ""
            )
        )


    @app.after_request
    def app_after_request(response):
        logger.debug('After request iniciado')
        
        uid = 'noset'
        uid_transaction = 'noset'

        if 'transaction_id' in g:
            uid_transaction = g.transaction_id

        with suppress(KeyError):
            logger.unbind('transaction_id')

        response.headers['transaction_id'] = uid_transaction
        return response


def register_error_handlers(app):
    @app.errorhandler(Exception)
    def handle_exception(e):
        logger.debug(f'Handle exception gerado {e}')
        return jsonify({"from": "Core", "message": "Erro interno"}), 503

    @app.errorhandler(NotFound)
    def handle_exception_not_found(e):
        logger.debug(f'App exception gerado: {e}')
        return jsonify({"from": "Core", "message": "Página não encontrada"}), 404

    @app.errorhandler(AppException)
    def app_exception(e):
        logger.debug(f'App exception gerado: {e}')
        return jsonify({"from": "App", "message": e.message}), e.status_code
