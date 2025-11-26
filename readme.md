# Text-to-Audio Generation Engine: Latent Diffusion Model Approach

## **Project Status & Goal**

| Attribute | Detail |
| :--- | :--- |
| **Status** | Proof-of-Concept Complete / Development Branch  |
| **Goal** | To generate coherent, high-fidelity music and audio clips based on natural language text descriptions by leveraging latent space modeling. |
| **Role** | **Team Lead & Data Scientist** |
| **Core Technology** | Latent Diffusion Model (LDM) for Audio Generation |

---

## **Key Architectural Overview**

This project utilizes a **Latent Diffusion Model (LDM)** architecture, which significantly improves the efficiency and quality of audio synthesis by operating in a lower-dimensional latent space.

| Component | Function | Contribution |
| :--- | :--- | :--- |
| **Variational Autoencoder (VAE)** | Compresses high-dimensional Mel-Spectrograms into a smaller, meaningful latent representation. | Training, validation, and ensuring a smooth latent distribution. |
| **Text Encoder** | Converts text prompts into rich embedding vectors (pre-trained **CLIP** model). | Integration and alignment of text features with the diffusion process. |
| **Diffusion UNet** | The core generative model. Denoises random noise in the latent space, conditioned on the text embeddings. | Defining the training loop and optimizing the cross-attention mechanism. |

---

## **My Role (Team Lead)**

My responsibilities system design, technical execution, and project management.

### **1. System Architecture & Project Management**

* **Pipeline Design:** Architected the entire multi-stage Text-to-Audio pipeline, defining the input/output contract between the VAE, the Text Encoder, and the Diffusion Model.
* **Dependency Management:** Standardized the team's development environment (e.g., using **Conda** and clear folder structure) to ensure reproducibility and streamline collaboration.

### **2. VAE Implementation and Data Engineering**

* **Data Strategy:** Oversaw the collection and cleaning of the audio dataset, focusing on generating consistent **Mel-Spectrograms** suitable for VAE training.
* **Model Training:** Defined the objective function and hyperparameter search for the VAE to ensure strong reconstruction quality while maintaining a regularized latent space. *Goal: Low Reconstruction Loss and Controlled KL Divergence*.
* **Integration:** Wrote the utility functions for encoding (audio $\rightarrow$ latent) and decoding (latent $\rightarrow$ audio) to facilitate seamless input/output for the Diffusion UNet.

### **3. Diffusion Model Refinement**

* **Conditional Alignment:** Modified and fine-tuned the Diffusion UNet's **cross-attention mechanisms** to effectively leverage the text embeddings for targeted audio generation.
* **Inference Optimization:** Implemented **noise schedulers** ( DDIM) and optimized the sampling process for faster and higher-quality audio generation at inference time.
* **Validation:** Developed internal scripts to qualitatively assess the alignment between generated audio and the input text prompts.

---

## **Demonstration & Results**

We successfully achieved a proof-of-concept demonstrating the model's ability to synthesize audio conditioned on text.

| Input Prompt | Audio Output Sample | Technical Note |
| :--- | :--- | :--- |
| **"Rthymic drum beats and synthwave."** | [sample generated audio](./sample_gen/drumsofenergies.wav) | Demonstrates the model's ability to capture the rhythmic structure, but suffers from noticeable spectral artifacts. |
| **"A soft piano melody playing in a dimly lit, cozy room."** | [sample generated audio](./sample_gen/cozypianosound.wav) | Demonstrates success in generating realistic sound effects. |

### **Training Metrics (Representative Data):**

* **VAE:** We achieved a final VAE validation reconstruction loss (MSE on Mel-Spectrograms) of approximately **$0.028$**.
* **Diffusion UNet:** The training loss converged around **$0.0113$** after **$120,000$** steps (or **$85$** epochs), indicating stable training.
* **Efficiency:** Working in the compressed latent space reduced the generation time by approximately **$55\%$** compared to a theoretical raw waveform diffusion model.

---

## **Technologies & Setup**

* **Language:** Python 3.9+
* **Frameworks:** `PyTorch`
* **Key Libraries:** `huggingface/diffusers`, `huggingface/transformers` (for the Text Encoder), `torchaudio`, `librosa`, `tqdm`.