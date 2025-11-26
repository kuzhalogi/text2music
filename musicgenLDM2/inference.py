from musicgenLDM2 import MODEL_PATH
from musicgenLDM2.preproccesor import model_loader

def genarate_audio(text):
    model = model_loader(MODEL_PATH)
    duration = 10
    audio = model(text, num_inference_steps=100, audio_length_in_s=duration).audios[0]
    return audio