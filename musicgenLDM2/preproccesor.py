import torch
from diffusers import AudioLDMPipeline

def model_loader(model_path):
    model = AudioLDMPipeline.from_pretrained(model_path)
    if torch.cuda.is_available():
        model = model.to('cuda')
    else:
        model = model.to('cpu')
    return model
