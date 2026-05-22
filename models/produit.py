from models import db


class Produit(db.Model):
    __tablename__ = "produit"
    __table_args__ = {"schema": "cours_sql"}

    id_produit = db.Column(db.Integer, primary_key=True)
    reference = db.Column(db.String(50), nullable=False)
    libelle = db.Column(db.String(150), nullable=False)
    prix_vente = db.Column(db.Numeric(10, 2), nullable=False)
    taille = db.Column(db.String(20))
    couleur = db.Column(db.String(50))
    id_categorie = db.Column(
        db.Integer,
        db.ForeignKey("cours_sql.categorie.id_categorie"),
        nullable=False,
    )

    categorie = db.relationship("Categorie", back_populates="produits")
    stock = db.relationship(
        "Stock",
        back_populates="produit",
        uselist=False,
    )
    lignes_commande = db.relationship("LigneCommande", back_populates="produit")

    @property
    def valeur_stock(self):
        if self.stock:
            return self.prix_vente * self.stock.quantite_disponible
        return 0

    def __repr__(self):
        return f"<Produit {self.reference}: {self.libelle}>"
