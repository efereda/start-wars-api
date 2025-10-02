"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Planet, Character, Favorite


#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

# ----------------------------
# ENDPOINTS PEOPLE (CHARACTERS)
# ----------------------------

@app.route('/people', methods=['GET'])
def get_all_people():
    people = Character.query.all()
    return jsonify([p.serialize() for p in people]), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_one_person(people_id):
    person = Character.query.get(people_id)
    if not person:
        return jsonify({"error": "Character not found"}), 404
    return jsonify(person.serialize()), 200


# ----------------------------
# ENDPOINTS PLANETS
# ----------------------------

@app.route('/planets', methods=['GET'])
def get_all_planets():
    planets = Planet.query.all()
    return jsonify([pl.serialize() for pl in planets]), 200

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_one_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"error": "Planet not found"}), 404
    return jsonify(planet.serialize()), 200


# ----------------------------
# ENDPOINTS USERS
# ----------------------------

@app.route('/users', methods=['GET'])
def get_all_users():
    users = User.query.all()
    return jsonify([u.serialize() for u in users]), 200


@app.route('/users/favorites', methods=['GET'])
def get_user_favorites():
    # Como no hay autenticación, devolvemos TODOS los favoritos
    favorites = Favorite.query.all()
    if not favorites:
        return jsonify({"message": "No favorites found"}), 200
    result = []
    for fav in favorites:
        fav_data = {
            "id": fav.id,
            "user_id": fav.user_id,
            "planet_id": fav.planet_id,
            "character_id": fav.character_id
        }
        result.append(fav_data)
    return jsonify(result), 200


# ----------------------------
# ENDPOINTS FAVORITES
# ----------------------------

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"error": "Planet not found"}), 404

    # usuario actual = simulado como id=1
    favorite = Favorite(user_id=1, planet_id=planet_id, character_id=None)
    db.session.add(favorite)
    db.session.commit()
    return jsonify({"message": f"Planet {planet_id} added to favorites"}), 201


@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    person = Character.query.get(people_id)
    if not person:
        return jsonify({"error": "Character not found"}), 404

    favorite = Favorite(user_id=1, planet_id=None, character_id=people_id)
    db.session.add(favorite)
    db.session.commit()
    return jsonify({"message": f"Character {people_id} added to favorites"}), 201


@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    favorite = Favorite.query.filter_by(planet_id=planet_id, user_id=1).first()
    if not favorite:
        return jsonify({"error": "Favorite planet not found"}), 404

    db.session.delete(favorite)
    db.session.commit()
    return jsonify({"message": f"Planet {planet_id} removed from favorites"}), 200


@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    favorite = Favorite.query.filter_by(character_id=people_id, user_id=1).first()
    if not favorite:
        return jsonify({"error": "Favorite character not found"}), 404

    db.session.delete(favorite)
    db.session.commit()
    return jsonify({"message": f"Character {people_id} removed from favorites"}), 200


# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
