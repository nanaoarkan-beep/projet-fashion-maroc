from models import db


class Categorie(db.Model):
    __tablename__ = "categorie"
    __table_args__ = {"schema": "cours_sql"}

    id_categorie = db.Column(db.Integer, primary_key=True)
    libelle_categorie = db.Column(db.String(100), nullable=False)

    produits = db.relationship("Produit", back_populates="categorie")

    def __repr__(self):
        return f"<Categorie {self.id_categorie}: {self.libelle_categorie}>"
