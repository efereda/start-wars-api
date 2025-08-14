from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
import datetime

db = SQLAlchemy()

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    username: Mapped[str] = mapped_column(nullable=False)
    first_name: Mapped[str] = mapped_column(nullable=False)
    last_name: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)
    create_at: Mapped[str] = mapped_column(DateTime, default= datetime.datetime.utcnow)
    favorite=db.relationship("Favorite")

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "first name": self.first_name,
            "last name": self.last_name,
            "create_at": self.create_at
            # do not serialize the password, its a security breach
        }

class Favorite (db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int]= mapped_column(ForeignKey("user.id"), nullable=False)
    planet_id: Mapped[int]= mapped_column(ForeignKey("planet.id"),nullable=False)
    character_id: Mapped[str] = mapped_column(ForeignKey("character.id"), nullable=False)


class Planet(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    climate: Mapped[str] = mapped_column(nullable=False)
    terrain: Mapped[str] = mapped_column(nullable=False)
    population: Mapped[int] = mapped_column(nullable=False)
    character: Mapped["Character"] = relationship(back_populates="homeworld", uselist=False)


class Character(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    gender: Mapped[str] = mapped_column(nullable=False)
    birth_year: Mapped[str] = mapped_column(nullable=False)
    homeworld_id: Mapped[int] = mapped_column(ForeignKey("planet.id"), unique=True)
    homeworld: Mapped["Planet"] = relationship(back_populates="character")
    