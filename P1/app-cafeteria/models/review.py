from db.database import db

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    comment = db.Column(db.String(250), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    item = db.relationship('Item')
