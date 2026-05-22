from models import db


class Stock(db.Model):
    __tablename__ = "stock"
    __table_args__ = {"schema": "cours_sql"}

    id_stock = db.Column(db.Integer, primary_key=True)
    id_produit = db.Column(
        db.Integer,
        db.ForeignKey("cours_sql.produit.id_produit"),
        nullable=False,
    )
    quantite_disponible = db.Column(db.Integer, nullable=False, default=0)
    seuil_minimum = db.Column(db.Integer, nullable=False, default=0)
    emplacement_rayon = db.Column(db.String(50))

    produit = db.relationship("Produit", back_populates="stock")

    @property
    def est_en_alerte(self):
        return self.quantite_disponible < self.seuil_minimum

    def __repr__(self):
        return f"<Stock {self.id_stock} produit={self.id_produit}>"
