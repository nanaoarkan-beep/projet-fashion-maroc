from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy.orm import joinedload
from werkzeug.exceptions import HTTPException

from models import db
from models.commande import CommandeFournisseur, StatutCommande
from models.ligne_commande import LigneCommande
from models.stock import Stock

livraisons_bp = Blueprint("livraisons", __name__)


@livraisons_bp.route("/")
def liste():
    commandes = (
        CommandeFournisseur.query.options(
            joinedload(CommandeFournisseur.fournisseur),
        )
        .order_by(CommandeFournisseur.date_commande.desc())
        .all()
    )
    return render_template("livraisons/liste.html", commandes=commandes)


# Alias endpoint TP : url_for("livraisons.page_livraisons") — même vue que liste()
livraisons_bp.add_url_rule("/", endpoint="page_livraisons", view_func=liste, methods=["GET"])


@livraisons_bp.route("/receptionner/<int:id_commande>", methods=["POST"])
def receptionner(id_commande):
    """
    POST /livraisons/receptionner/<id_commande>
    Schéma : commande_fournisseur.statut, ligne_commande.quantite_recue,
             stock.quantite_disponible (lien stock.id_produit = ligne.id_produit).
    """
    commande = (
        CommandeFournisseur.query.options(
            joinedload(CommandeFournisseur.lignes).joinedload(LigneCommande.produit),
        )
        .filter_by(id_commande=id_commande)
        .first()
    )
    if commande is None:
        abort(404)

    try:
        for ligne in commande.lignes:
            quantite_saisie = _lire_quantite_formulaire(ligne.id_ligne)
            _valider_quantite_reception(ligne, quantite_saisie)

            if quantite_saisie == 0:
                continue

            ligne.quantite_recue += quantite_saisie

            stock = Stock.query.filter_by(id_produit=ligne.id_produit).first()
            if stock is None:
                raise ValueError(
                    f"Aucun stock trouvé pour id_produit={ligne.id_produit}."
                )
            stock.quantite_disponible += quantite_saisie

        commande.statut = StatutCommande.LIVREE

        db.session.flush()
        db.session.commit()

        print(
            f"[RECEPTION OK] Commande {id_commande} -> LIVREE, "
            f"{len(commande.lignes)} ligne(s) mise(s) à jour.",
            flush=True,
        )
        flash("Réception enregistrée avec succès", "success")
        return redirect(url_for("livraisons.page_livraisons"))

    except HTTPException:
        raise
    except Exception as e:
        db.session.rollback()
        print(
            f"[RECEPTION ERREUR] Commande {id_commande} : {type(e).__name__} — {e}",
            flush=True,
        )
        flash(f"Erreur : {str(e)}", "danger")
        return redirect(url_for("livraisons.detail", id_commande=id_commande))


@livraisons_bp.route("/<int:id_commande>", methods=["GET"])
def detail(id_commande):
    commande = (
        CommandeFournisseur.query.options(
            joinedload(CommandeFournisseur.fournisseur),
            joinedload(CommandeFournisseur.lignes).joinedload(LigneCommande.produit),
        )
        .filter_by(id_commande=id_commande)
        .first()
    )
    if commande is None:
        abort(404)
    return render_template("livraisons/detail.html", commande=commande)


@livraisons_bp.route("/<int:id_commande>", methods=["POST"])
def reception(id_commande):
    commande = (
        CommandeFournisseur.query.options(
            joinedload(CommandeFournisseur.lignes).joinedload(LigneCommande.produit),
        )
        .filter_by(id_commande=id_commande)
        .first()
    )
    if commande is None:
        abort(404)

    try:
        for ligne in commande.lignes:
            quantite_recue_input = _lire_quantite_formulaire(ligne.id_ligne)

            if quantite_recue_input < 0:
                raise ValueError("Les quantités reçues ne peuvent pas être négatives.")

            if ligne.quantite_recue + quantite_recue_input > ligne.quantite_commandee:
                ref = ligne.produit.reference if ligne.produit else ligne.id_produit
                raise ValueError(
                    f"Quantité reçue trop élevée pour le produit {ref} "
                    f"(max. {ligne.quantite_commandee - ligne.quantite_recue} unité(s))."
                )

            if quantite_recue_input == 0:
                continue

            ligne.quantite_recue += quantite_recue_input

            stock = Stock.query.filter_by(id_produit=ligne.id_produit).first()
            if stock is None:
                raise ValueError(
                    f"Aucun stock trouvé pour le produit n°{ligne.id_produit}."
                )
            stock.quantite_disponible += quantite_recue_input

        if all(l.quantite_recue >= l.quantite_commandee for l in commande.lignes):
            commande.statut = StatutCommande.LIVREE
        else:
            commande.statut = StatutCommande.EN_COURS

        db.session.commit()
        flash("Réception enregistrée avec succès", "success")
        return redirect(url_for("dashboard.index"))

    except Exception as e:
        db.session.rollback()
        flash(f"Erreur : {str(e)}", "danger")
        return redirect(url_for("livraisons.detail", id_commande=id_commande))


def _lire_quantite_formulaire(id_ligne: int) -> int:
    valeur = request.form.get(f"quantite_recue_{id_ligne}", "0").strip()
    try:
        return int(valeur)
    except ValueError as exc:
        raise ValueError(f"Quantité invalide pour la ligne {id_ligne}.") from exc


def _quantite_max_recevable(ligne: LigneCommande) -> int:
    return ligne.quantite_commandee - ligne.quantite_recue


def _valider_quantite_reception(ligne: LigneCommande, quantite: int) -> None:
    if quantite < 0:
        raise ValueError("Les quantités reçues ne peuvent pas être négatives.")
    if quantite > _quantite_max_recevable(ligne):
        ref = ligne.produit.reference if ligne.produit else ligne.id_produit
        raise ValueError(
            f"Quantité reçue trop élevée pour le produit {ref} "
            f"(max. {_quantite_max_recevable(ligne)} unité(s))."
        )


def _mettre_a_jour_stock(id_produit: int, quantite: int) -> None:
    stock = Stock.query.filter_by(id_produit=id_produit).first()
    if stock is None:
        raise ValueError(f"Aucun stock trouvé pour le produit n°{id_produit}.")
    stock.quantite_disponible += quantite


def _appliquer_reception(commande: CommandeFournisseur) -> None:
    for ligne in commande.lignes:
        quantite_recue_input = _lire_quantite_formulaire(ligne.id_ligne)
        _valider_quantite_reception(ligne, quantite_recue_input)

        if quantite_recue_input == 0:
            continue

        ligne.quantite_recue += quantite_recue_input
        _mettre_a_jour_stock(ligne.id_produit, quantite_recue_input)

    commande.statut = StatutCommande.LIVREE
