
import base64
from io import BytesIO

from flask import Blueprint, jsonify, send_file
from app import logger

from app.common.minio import get_minio_client, ensure_bucket
from app.config import Config
from minio.error import S3Error


api_bp = Blueprint('api', __name__)

@api_bp.route('/', methods=['GET'])
def home_api():
    logger.info("Get /api/hello inicial")
    return jsonify({"from": "Core", "message": "API"})


@api_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({"from": "Core", "status": "OK", })


@api_bp.route('/upload', methods=['POST'])
def upload_image():
    try:
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({"error": "Image data is required"}), 400

        # Decodifica a imagem base64
        image_data = base64.b64decode(data['image'])
        image_id = str(uuid.uuid4())
        
        # Inicializa o cliente MinIO
        client = get_minio_client()
        ensure_bucket(client, Config.MINIO_BUCKET)
        
        # Faz upload da imagem
        client.put_object(
            Config.MINIO_BUCKET,
            image_id,
            BytesIO(image_data),
            length=len(image_data),
            content_type='image/jpeg'
        )
        
        return jsonify({"image_id": image_id}), 201
    
    except ValueError as ve:
        return jsonify({"error": "Invalid base64 data"}), 400
    except S3Error as se:
        return jsonify({"error": f"MinIO error: {str(se)}"}), 500
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@api_bp.route('/<image_id>', methods=['GET'])
def get_image(image_id):
    try:
        # Inicializa o cliente MinIO
        client = get_minio_client()
        ensure_bucket(client, Config.MINIO_BUCKET)
        
        # Busca a imagem
        response = client.get_object(Config.MINIO_BUCKET, image_id)
        return send_file(response, mimetype='image/jpeg')
    
    except S3Error as se:
        if se.code == 'NoSuchKey':
            return jsonify({"error": "Image not found"}), 404
        return jsonify({"error": f"MinIO error: {str(se)}"}), 500
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500
