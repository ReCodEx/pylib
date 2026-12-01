import hashlib

from flask import Blueprint, jsonify, request
from ..utils.success_wrapper import wrap
from ..utils import constants

api_bp = Blueprint('files', __name__)

# content of the (partially) uploaded files, the mock server handles only one upload at a time
uploaded_content = bytearray()


@api_bp.route('/v1/uploaded-files/partial', methods=['POST'])
def start_partial():
    uploaded_content.clear()
    return jsonify(wrap({"id": constants.uuid})), 200


@api_bp.route('/v1/uploaded-files/partial/<id>', methods=['PUT'])
def append_partial(id):
    if request.content_type != "application/octet-stream":
        return jsonify({"success": False, "code": 400, "error": {"message": "Invalid content type"}}), 400
    if int(request.args.get("offset", -1)) != len(uploaded_content):
        return jsonify({"success": False, "code": 400, "error": {"message": "Invalid offset"}}), 400
    uploaded_content.extend(request.get_data())
    return jsonify(wrap({"id": constants.uuid})), 200


@api_bp.route('/v1/uploaded-files/partial/<id>', methods=['POST'])
def complete_partial(id):
    return jsonify(wrap({"id": constants.uuid})), 200


@api_bp.route('/v1/uploaded-files/<id>/digest', methods=['GET'])
def digest(id):
    return jsonify(wrap({"digest": hashlib.sha1(uploaded_content).hexdigest()})), 200
