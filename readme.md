# Text-to-Audio Generation Engine

A latent diffusion model that generates music and audio clips from natural language text prompts. The system combines a Variational Autoencoder, a CLIP text encoder, and a diffusion UNet to synthesize audio conditioned on a written description.

## Overview

Raw audio waveforms are high-dimensional and slow to generate directly. This project works in a compressed latent space instead. A VAE encodes Mel-Spectrograms into a smaller representation, the diffusion model generates in that latent space, and the VAE decodes the result back into audio. This approach reduces generation time by roughly 55 percent compared to raw waveform diffusion.

The result is a working proof-of-concept that turns prompts like "a soft piano melody in a dimly lit room" into audio samples.

## Architecture

| Component | Function |
| :--- | :--- |
| Variational Autoencoder (VAE) | Compresses Mel-Spectrograms into a lower-dimensional latent representation and decodes them back to audio. |
| Text Encoder (CLIP) | Converts text prompts into embedding vectors that condition the generation. |
| Diffusion UNet | Denoises random latent noise into a coherent audio latent, guided by the text embeddings through cross-attention. |

The pipeline runs in three stages. Text goes through the CLIP encoder to produce embeddings. The diffusion UNet starts from random noise in the latent space and denoises it step by step, conditioned on those embeddings. The VAE decoder turns the final latent into a Mel-Spectrogram, which converts back into an audio waveform.

## Results

We reached a working proof-of-concept that synthesizes audio matching the input prompt.

| Input Prompt | Output | Note |
| :--- | :--- | :--- |
| "Rhythmic drum beats and synthwave." | [sample](./sample_gen/drumsofenergies.wav) | Captures the rhythmic structure, with some spectral artifacts. |
| "A soft piano melody playing in a dimly lit, cozy room." | [sample](./sample_gen/cozypianosound.wav) | Produces a realistic, coherent sound. |

Training metrics:

- VAE validation reconstruction loss (MSE on Mel-Spectrograms): about 0.028
- Diffusion UNet training loss converged near 0.0113 after 120,000 steps (85 epochs), indicating stable training
- Latent-space generation reduced inference time by about 55 percent versus raw waveform diffusion

## My Contribution

I built and trained the VAE and owned the data engineering behind it. This covered:

- Collecting and cleaning the audio dataset and generating consistent Mel-Spectrograms for training
- Defining the VAE objective and running the hyperparameter search to balance reconstruction quality against a regularized latent space
- Writing the encode and decode utilities that connect audio to the latent space and back, so the diffusion model had a clean input and output contract

The text encoder integration and diffusion UNet work were handled by other team members.

## Technologies

- Language: Python 3.9+
- Framework: PyTorch
- Key libraries: huggingface/diffusers, huggingface/transformers, torchaudio, librosa, tqdm

## Status

Proof-of-concept complete. The model synthesizes audio from text prompts with recognizable structure and quality, and serves as a foundation for further work on fidelity and prompt alignment.
