from models import db


class Fournisseur(db.Model):
    __tablename__ = "fournisseur"
    __table_args__ = {"schema": "cours_sql"}

    id_fournisseur = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    telephone = db.Column(db.String(30))
    email = db.Column(db.String(150))
    adresse = db.Column(db.String(255))

    commandes = db.relationship("CommandeFournisseur", back_populates="fournisseur")

    def __repr__(self):
        return f"<Fournisseur {self.id_fournisseur}: {self.nom}>"
