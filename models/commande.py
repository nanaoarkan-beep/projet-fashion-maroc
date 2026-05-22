import enum

from sqlalchemy import Enum

from models import db


class StatutCommande(enum.Enum):
    EN_ATTENTE = "EN_ATTENTE"
    EN_COURS = "EN_COURS"
    LIVREE = "LIVREE"
    ANNULEE = "ANNULEE"


class CommandeFournisseur(db.Model):
    __tablename__ = "commande_fournisseur"
    __table_args__ = {"schema": "cours_sql"}

    id_commande = db.Column(db.Integer, primary_key=True)
    id_fournisseur = db.Column(
        db.Integer,
        db.ForeignKey("cours_sql.fournisseur.id_fournisseur"),
        nullable=False,
    )
    date_commande = db.Column(db.Date, nullable=False)
    statut = db.Column(
        Enum(StatutCommande, name="statut_commande", schema="cours_sql", native_enum=False),
        nullable=False,
    )
    date_livraison_prev = db.Column(db.Date)

    fournisseur = db.relationship("Fournisseur", back_populates="commandes")
    lignes = db.relationship("LigneCommande", back_populates="commande")

    @property
    def montant_total(self):
        return sum(
            l.quantite_commandee * l.prix_unitaire_achat
            for l in self.lignes
        )

    def __repr__(self):
        return f"<CommandeFournisseur {self.id_commande} — {self.statut}>"
