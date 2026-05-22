from models import db


class LigneCommande(db.Model):
    __tablename__ = "ligne_commande"
    __table_args__ = {"schema": "cours_sql"}

    id_ligne = db.Column(db.Integer, primary_key=True)
    id_commande = db.Column(
        db.Integer,
        db.ForeignKey("cours_sql.commande_fournisseur.id_commande"),
        nullable=False,
    )
    id_produit = db.Column(
        db.Integer,
        db.ForeignKey("cours_sql.produit.id_produit"),
        nullable=False,
    )
    quantite_commandee = db.Column(db.Integer, nullable=False)
    quantite_recue = db.Column(db.Integer, nullable=False, default=0)
    prix_unitaire_achat = db.Column(db.Numeric(10, 2), nullable=False)

    commande = db.relationship("CommandeFournisseur", back_populates="lignes")
    produit = db.relationship("Produit", back_populates="lignes_commande")

    def __repr__(self):
        return f"<LigneCommande {self.id_ligne} cmd={self.id_commande}>"
