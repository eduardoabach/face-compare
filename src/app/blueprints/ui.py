
from flask import Blueprint, render_template
from app import logger


ui_bp = Blueprint('ui', __name__)

@ui_bp.route('/', methods=['GET'])
def index():
    logger.info("Get index iniciado")
    return render_template('index.html', message="exemple param text")
