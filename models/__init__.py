from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from models.categorie import Categorie  # noqa: E402, F401
from models.commande import CommandeFournisseur, StatutCommande  # noqa: E402, F401
from models.fournisseur import Fournisseur  # noqa: E402, F401
from models.ligne_commande import LigneCommande  # noqa: E402, F401
from models.produit import Produit  # noqa: E402, F401
from models.stock import Stock  # noqa: E402, F401

__all__ = [
    "db",
    "Categorie",
    "CommandeFournisseur",
    "StatutCommande",
    "Fournisseur",
    "LigneCommande",
    "Produit",
    "Stock",
]
