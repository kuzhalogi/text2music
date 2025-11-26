import numpy as np
import base64

def audiotostr(audio):
    arr_bytes = audio.tobytes()
    arr_str = base64.b64decode(arr_bytes).decode('utf-8')
    return arr_str

def strtoaudio(str):
    arr_bytes = base64.b64decode(str)
    arr = np.frombuffer(arr_bytes, dtype=np.float32)
    return arr
