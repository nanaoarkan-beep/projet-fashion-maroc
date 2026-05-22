import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import CommandeFournisseur, StatutCommande, Stock
from sqlalchemy.orm import joinedload

with app.app_context():
    cmd = (
        CommandeFournisseur.query.options(joinedload(CommandeFournisseur.lignes))
        .filter_by(id_commande=203)
        .first()
    )
    if not cmd:
        print("commande 203 introuvable")
    else:
        print("statut:", cmd.statut, type(cmd.statut))
        for l in cmd.lignes:
            s = Stock.query.filter_by(id_produit=l.id_produit).first()
            print(
                f"ligne {l.id_ligne} prod {l.id_produit} "
                f"cmd={l.quantite_commandee} recu={l.quantite_recue} stock={s.quantite_disponible if s else None}"
            )

    data = {}
    if cmd:
        for l in cmd.lignes:
            data[f"quantite_recue_{l.id_ligne}"] = str(
                l.quantite_commandee - l.quantite_recue
            )

client = app.test_client()
r = client.post("/livraisons/203", data=data, follow_redirects=True)
print("POST status:", r.status_code)
body = r.get_data(as_text=True)
if "Erreur" in body:
    import re

    m = re.search(r"alert-danger[^>]*>([^<]+)", body)
    print("flash:", m.group(1).strip() if m else "danger alert found")

with app.app_context():
    cmd = CommandeFournisseur.query.filter_by(id_commande=203).first()
    print("apres statut:", cmd.statut)
    for pid in (6, 7, 8):
        s = Stock.query.filter_by(id_produit=pid).first()
        if s:
            print(f"stock prod {pid}: {s.quantite_disponible}")
