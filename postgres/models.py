from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Text, TIMESTAMP
from sqlalchemy.orm import relationship, declarative_base, sessionmaker
from sqlalchemy.sql import func

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/generated_musics"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

class Track(Base):
    __tablename__ = "tracks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    audio_data = Column(Text, nullable=False)
    mood = Column(String)
    youtube_link = Column(String)
    created_at = Column(TIMESTAMP, server_default=func.now())
    user = relationship("User", back_populates="tracks")

class Playlist(Base):
    __tablename__ = "playlists"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    user = relationship("User", back_populates="playlists")
    tracks = relationship("Track", secondary="playlist_tracks", back_populates="playlists")

class PlaylistTrack(Base):
    __tablename__ = "playlist_tracks"
    playlist_id = Column(Integer, ForeignKey("playlists.id"), primary_key=True)
    track_id = Column(Integer, ForeignKey("tracks.id"), primary_key=True)

class Mood(Base):
    __tablename__ = "moods"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

class History(Base):
    __tablename__ = "history"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    track_id = Column(Integer, ForeignKey("tracks.id"), nullable=False)
    accessed_at = Column(TIMESTAMP, server_default=func.now())

class Collaboration(Base):
    __tablename__ = "collaborations"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    track_id = Column(Integer, ForeignKey("tracks.id"), nullable=False)
    session_id = Column(String, nullable=False)
    role = Column(String)
    joined_at = Column(TIMESTAMP, server_default=func.now())

class Analytics(Base):
    __tablename__ = "analytics"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String)
    details = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

User.tracks = relationship("Track", order_by=Track.id, back_populates="user")
User.playlists = relationship("Playlist", order_by=Playlist.id, back_populates="user")
User.history = relationship("History", order_by=History.id, back_populates="user")
User.collaborations = relationship("Collaboration", order_by=Collaboration.id, back_populates="user")
User.analytics = relationship("Analytics", order_by=Analytics.id, back_populates="user")

Track.playlists = relationship("Playlist", secondary="playlist_tracks", back_populates="tracks")

Base.metadata.create_all(bind=engine)
