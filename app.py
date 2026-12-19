import os

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'sqlite:///coordenadas.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Coordenada(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    androidId = db.Column(db.String(50), nullable=False)

@app.route('/api/location', methods=['POST'])
def manejar_coordenadas():
    if request.method == 'POST':
        datos = request.get_json(silent=True)
        if not isinstance(datos, dict):
            return jsonify({'error': 'El cuerpo debe ser un objeto JSON'}), 400

        if not all(campo in datos for campo in ('latitude', 'longitude', 'androidId')):
            return jsonify({'error': 'Datos de coordenadas incompletos'}), 400

        latitude = datos['latitude']
        longitude = datos['longitude']
        android_id = datos['androidId']
        if (
            isinstance(latitude, bool)
            or not isinstance(latitude, (int, float))
            or not -90 <= latitude <= 90
            or isinstance(longitude, bool)
            or not isinstance(longitude, (int, float))
            or not -180 <= longitude <= 180
            or not isinstance(android_id, str)
            or not android_id
            or len(android_id) > 50
        ):
            return jsonify({'error': 'Datos de coordenadas inválidos'}), 400

        try:
            nueva_coordenada = Coordenada(
                latitude=latitude,
                longitude=longitude,
                androidId=android_id
            )
            db.session.add(nueva_coordenada)
            db.session.commit()
            return jsonify({'mensaje': 'Coordenadas agregadas correctamente'}), 200
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify({'error': 'Error al guardar las coordenadas'}), 500


@app.route('/api/location', methods=['GET'])
def obtener_coordenadas():
    try:
        coordenadas = Coordenada.query.all()
        return jsonify([
            {
                'latitude': c.latitude,
                'longitude': c.longitude,
                'androidId': c.androidId
            } for c in coordenadas
        ]), 200
    except SQLAlchemyError:
        return jsonify({'error': 'Error al obtener las coordenadas'}), 500


with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8001)
