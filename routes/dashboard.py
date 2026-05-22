from flask import Blueprint, jsonify, redirect, render_template, url_for
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from models import CommandeFournisseur, Produit, StatutCommande, db
from models.categorie import Categorie
from models.stock import Stock

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def accueil():
    return redirect(url_for("dashboard.index"))


@dashboard_bp.route("/dashboard")
def index():
    produits = (
        Produit.query.options(
            joinedload(Produit.stock),
            joinedload(Produit.categorie),
        )
        .order_by(Produit.reference)
        .all()
    )

    produits_alerte = [
        p for p in produits if p.stock is not None and p.stock.est_en_alerte
    ]

    commandes_en_cours = (
        CommandeFournisseur.query.options(
            joinedload(CommandeFournisseur.fournisseur),
        )
        .filter(CommandeFournisseur.statut == StatutCommande.EN_COURS)
        .order_by(CommandeFournisseur.date_commande.desc())
        .all()
    )

    valeur_totale_stock = sum(p.valeur_stock for p in produits)

    return render_template(
        "dashboard/index.html",
        nb_produits=len(produits),
        nb_alertes=len(produits_alerte),
        nb_commandes_en_cours=len(commandes_en_cours),
        valeur_totale_stock=valeur_totale_stock,
        produits_alerte=produits_alerte,
        commandes_en_cours=commandes_en_cours,
    )


@dashboard_bp.route("/api/stock-par-categorie")
def api_stock_par_categorie():
    """Valeur du stock (quantite_disponible × prix_vente) groupée par catégorie."""
    rows = (
        db.session.query(
            Categorie.libelle_categorie.label("nom_categorie"),
            func.coalesce(
                func.sum(Stock.quantite_disponible * Produit.prix_vente),
                0,
            ).label("valeur_stock"),
        )
        .join(Produit, Produit.id_categorie == Categorie.id_categorie)
        .join(Stock, Stock.id_produit == Produit.id_produit)
        .group_by(Categorie.id_categorie, Categorie.libelle_categorie)
        .order_by(Categorie.libelle_categorie)
        .all()
    )
    return jsonify(
        {
            "labels": [row.nom_categorie for row in rows],
            "values": [float(row.valeur_stock) for row in rows],
            "unite": "DH",
        }
    )
