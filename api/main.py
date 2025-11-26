import sys
sys.path.append('/media/kuzhalogi/Storage/alml/lib/python3.10/site-packages')
import os
import boto3
import base64
import logging
import psycopg2
import numpy as np
from gtts import gTTS
import soundfile as sf
from typing import List
from datetime import datetime
from pydantic import BaseModel
from fastapi.responses import JSONResponse 
from musicgenLDM2.inference import genarate_audio
from fastapi import FastAPI, HTTPException, Depends, Request

BUCKET_NAME = 'audiogenbucket'
AWS_ACCESS_KEY_ID = "keyid"
AWS_SECRET_ACCESS_KEY = "accesskey"
AWS_REGION = "eu-north-1"

#s3 bucket
s3_client = boto3.client(
    's3',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    region_name=os.getenv('AWS_REGION')
)

logging.basicConfig(level=logging.ERROR)

app = FastAPI()

def get_db_connection():
    conn = psycopg2.connect(
        dbname="audio_history",
        user="postgres",
        password="postgres",
        host="localhost"
    )
    return conn
        
def audiotostr(audio):
    arr_bytes = audio.tobytes()
    arr_str = base64.b64encode(arr_bytes).decode('utf-8')
    return arr_str

def strtoaudio(str):
    arr_bytes = base64.b64decode(str)
    arr = np.frombuffer(arr_bytes, dtype=np.float32)
    return arr

class AudioRequest(BaseModel):
    input_text: str
    filename: str
    mood: str

class PlaylistRequest(BaseModel):
    playlist_name: str
    audio_id: int

class Playlist(BaseModel):
    playlist_name: str
    audio_id: int = 0

def sanitize_playlist_name(name: str) -> str:
    """Sanitize playlist name to avoid spaces and special characters."""
    return name.replace(" ", "_").replace("-", "_").replace(".", "_")

class AudioInfo(BaseModel):
    id: int
    filename: str
    mood: str

@app.post("/generate-audio/")
async def generate_audio_endpoint(request: AudioRequest):
    try:
        audio_data = genarate_audio(request.input_text)
        audio_str = audiotostr(audio_data)
        print(type(audio_str))
        audio_file_name = f"{request.filename}.wav"
        sf.write(audio_file_name, audio_data, 16000)
        
        try:
            s3_client.upload_file(audio_file_name, BUCKET_NAME, audio_file_name)
        except Exception as upload_err:
            return JSONResponse(content={"error": f"Failed to upload to S3: {str(upload_err)}"}, status_code=500)
        file_url = f"https://{BUCKET_NAME}.s3.amazonaws.com/{audio_file_name}"

        try:
            s3_client.head_object(Bucket=BUCKET_NAME, Key=audio_file_name)
        except Exception as head_err:
            return JSONResponse(content={"error": f"File not found in S3 after upload: {str(head_err)}"}, status_code=500)
        if not os.path.exists(audio_file_name):
            raise HTTPException(status_code=500, detail="Failed to write the audio file locally.")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO audio_history (filename, mood, audio_base64) VALUES (%s, %s, %s)",
            (request.filename, request.mood, audio_str)
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"filename": audio_file_name, "audio": audio_str,"share_url":file_url}
    except Exception as e:
        print(f"Error in /generate-audio/: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-tts/")
async def generate_tts_endpoint(request: AudioRequest):
    try:
        tts = gTTS(request.input_text)
        tts_file = f"{request.filename}.mp3"
        tts.save(tts_file)
        
        with open(tts_file, "rb") as f:
            audio_b64 = base64.b64encode(f.read()).decode('utf-8')
        
        os.remove(tts_file)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO audio_history (filename, mood, audio_base64) VALUES (%s, %s, %s)",
            (request.filename, request.mood, audio_b64)
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"audio": audio_b64, "filename": request.filename + ".mp3"}
    except Exception as e:
        print(f"Error in /generate-tts/: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history/")
async def get_history():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, filename, mood, audio_base64, timestamp FROM audio_history ORDER BY timestamp DESC")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        history = [{"id": row[0], "filename": row[1], "mood": row[2], "audio_base64": row[3], "timestamp": row[4]} for row in rows]
        return {"history": history}
    except Exception as e:
        print(f"Error in /history/: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/delete-audio/")
async def delete_audio(audio_info: AudioInfo):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM audio_history WHERE id = %s", (audio_info.id,))
        
        playlists = get_playlists()["playlists"]
        for playlist in playlists:
            sanitized_name = sanitize_playlist_name(playlist)
            cur.execute(f"""
                DELETE FROM "{sanitized_name}"
                WHERE audio_id = %s;
            """, (audio_info.id))
        
        conn.commit()
        return {"message": "Audio deleted successfully."}
    except Exception as e:
        conn.rollback()
        error_message = str(e)
        raise HTTPException(status_code=400, detail=error_message)
    finally:
        cur.close()
        conn.close()


@app.post("/create-playlist/")
async def create_playlist(playlist: Playlist):
    conn = get_db_connection()
    cur = conn.cursor()
    sanitized_name = sanitize_playlist_name(playlist.playlist_name)
    try:
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS "{sanitized_name}" (
                id SERIAL PRIMARY KEY,
                audio_id INTEGER
            );
        """)
        conn.commit()
        return {"message": "Playlist created successfully."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cur.close()
        conn.close()

@app.post("/add-to-playlist/")
async def add_to_playlist(playlist: Playlist):
    conn = get_db_connection()
    cur = conn.cursor()
    sanitized_name = sanitize_playlist_name(playlist.playlist_name)
    try:
        cur.execute(f"""
            INSERT INTO "{sanitized_name}" (audio_id)
            VALUES (%s);
        """, (playlist.audio_id,))
        conn.commit()
        return {"message": "Audio added to playlist successfully."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cur.close()
        conn.close()

@app.post("/remove-from-playlist/")
async def remove_from_playlist(playlist: Playlist):
    conn = get_db_connection()
    cur = conn.cursor()
    sanitized_name = sanitize_playlist_name(playlist.playlist_name)
    try:
        cur.execute(f"""
            DELETE FROM "{sanitized_name}"
            WHERE audio_id = %s;
        """, (playlist.audio_id,))
        conn.commit()
        return {"message": "Audio removed from playlist successfully."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cur.close()
        conn.close()

@app.post("/delete-playlist/")
async def delete_playlist(playlist: Playlist):
    conn = get_db_connection()
    cur = conn.cursor()
    sanitized_name = sanitize_playlist_name(playlist.playlist_name)
    try:
        cur.execute(f"""
            DROP TABLE IF EXISTS "{sanitized_name}";
        """)
        conn.commit()
        return {"message": "Playlist deleted successfully."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cur.close()
        conn.close()

@app.get("/get-playlists/")
async def get_playlists():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema='public';"
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        playlists = [row[0] for row in rows if row[0] != "audio_history"]
        return {"playlists": playlists}
    except Exception as e:
        print(f"Error in /get-playlists/: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get-playlist-contents/")
async def get_playlist_contents(playlist_name: str):
    try:
        sanitized_name = sanitize_playlist_name(playlist_name)
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f"""
            SELECT audio_id FROM "{sanitized_name}";
        """)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        audio_ids = [row[0] for row in rows]
        return {"audio_ids": audio_ids}
    except Exception as e:
        print(f"Error in /get-playlist-contents/: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get-audio-info/{audio_id}")
async def get_audio_info(audio_id: int):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, filename, mood, audio_base64 FROM audio_history WHERE id = %s",
            (audio_id,)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row:
            return {"id": row[0], "filename": row[1], "mood": row[2], "audio_base64": row[3]}
        else:
            raise HTTPException(status_code=404, detail="Audio not found")
    except Exception as e:
        print(f"Error in /get-audio-info/: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get-audio/")
async def get_audio(audio_id: int):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT filename, audio_base64 FROM audio_history WHERE id = %s", (audio_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row:
            filename, audio_base64 = row
            return {"filename": filename, "audio_base64": audio_base64}
        else:
            raise HTTPException(status_code=404, detail="Audio not found")
    except Exception as e:
        print(f"Error in /get-audio/: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
