
from flask import Blueprint, Response
from app import logger


core_bp = Blueprint('core', __name__)

@core_bp.route('/favicon.ico')
def favicon():
    return Response(status=200)
