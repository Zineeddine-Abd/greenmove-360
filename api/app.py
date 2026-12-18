"""API GreenMove : une seule application avec trois domaines."""

from flask import Flask

from clients import clients
from vehicules import vehicules
from reservations import reservations

app = Flask(__name__)
app.json.ensure_ascii = False  # garde les accents lisibles dans le JSON

app.register_blueprint(clients)
app.register_blueprint(vehicules)
app.register_blueprint(reservations)
