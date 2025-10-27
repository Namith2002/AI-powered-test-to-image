from flask import Flask, render_template, request, jsonify
from transformers import pipeline
from diffusers import StableDiffusionPipeline
import torch
from PIL import Image
import io
import base64
import os
from datetime import datetime

app = Flask(__name__)

# Initialize models
device = "cuda" if torch.cuda.is_available() else "cpu"
torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

# --- Text Generator (FLAN-T5-Large for better creative prompt enhancement) ---
print("Loading text generation model...")
text_generator = pipeline(
    "text2text-generation",
    model="google/flan-t5-large",
    device="cuda" if torch.cuda.is_available() else "cpu"
)

# --- Stable Diffusion Image Generator ---
print("Loading Stable Diffusion model...")
try:
    image_generator = StableDiffusionPipeline.from_pretrained(
        "CompVis/stable-diffusion-v1-4",
        torch_dtype=torch_dtype,
        safety_checker=None,
        requires_safety_checker=False
    )
    image_generator = image_generator.to(device)
    image_generator.enable_attention_slicing()
    if torch.cuda.is_available():
        image_generator.enable_vae_tiling()
        torch.backends.cudnn.benchmark = True
except Exception as e:
    print(f"Error initializing Stable Diffusion: {e}")
    raise

# Create directory for images
os.makedirs('static/generated_images', exist_ok=True)

# --- Function: Generate Detailed Prompt ---
def generate_image_prompt(user_text):
    """
    Converts a simple user text into a highly detailed image prompt
    with realistic and artistic elements.
    """
    try:
        enhancement_prompt = f"""
You are a creative AI that converts short text descriptions into vivid, realistic, and cinematic image prompts.
Describe the scene with realistic details, background, lighting, camera view, mood, and artistic style.

Input: "{user_text}"
Output:
"""
        generated_text = text_generator(
            enhancement_prompt,
            max_length=250,
            num_return_sequences=1
        )[0]['generated_text']

        # Clean up output
        return generated_text.strip()

    except Exception as e:
        print(f"Error enhancing prompt: {e}")
        return user_text

# --- Function: Generate Image ---
def generate_image_with_api(prompt):
    try:
        image = image_generator(prompt).images[0]
        img_buffer = io.BytesIO()
        image.save(img_buffer, format='PNG')
        return img_buffer.getvalue()
    except Exception as e:
        print(f"Error generating image: {e}")
        return None

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_image():
    try:
        data = request.get_json()
        user_text = data.get('text', '').strip()

        if not user_text:
            return jsonify({'error': 'Please provide text to generate an image'}), 400

        print(f"Original text: {user_text}")
        enhanced_prompt = generate_image_prompt(user_text)
        print(f"Enhanced prompt: {enhanced_prompt}")

        image_data = generate_image_with_api(enhanced_prompt)
        if image_data is None:
            return jsonify({'error': 'Failed to generate image'}), 500

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"generated_{timestamp}.png"
        filepath = os.path.join('static/generated_images', filename)

        with open(filepath, 'wb') as f:
            f.write(image_data)

        img_base64 = base64.b64encode(image_data).decode('utf-8')

        return jsonify({
            'success': True,
            'original_text': user_text,
            'enhanced_prompt': enhanced_prompt,
            'image_data': f"data:image/png;base64,{img_base64}",
            'image_path': f"/static/generated_images/{filename}"
        })

    except Exception as e:
        print(f"Error in generate_image: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_history():
    try:
        images_dir = 'static/generated_images'
        if not os.path.exists(images_dir):
            return jsonify({'images': []})

        images = []
        for filename in os.listdir(images_dir):
            if filename.endswith(('.png', '.jpg', '.jpeg')):
                filepath = os.path.join(images_dir, filename)
                timestamp = os.path.getctime(filepath)
                images.append({
                    'filename': filename,
                    'path': f"/static/generated_images/{filename}",
                    'timestamp': timestamp
                })

        images.sort(key=lambda x: x['timestamp'], reverse=True)
        return jsonify({'images': images[:20]})
    except Exception as e:
        print(f"Error getting history: {e}")
        return jsonify({'images': []})

# --- Run App ---
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
