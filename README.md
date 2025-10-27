# AI-Powered Text-to-Image Generator

A Flask web application that uses Google's Gemini AI to enhance text prompts and generate images.

## Features

- ✨ Text prompt enhancement using Gemini AI
- 🖼️ Image generation (placeholder implementation)
- 📱 Responsive web interface
- 📚 History of generated images
- 🎨 Modern, animated UI

## Setup Instructions

### 1. Prerequisites
- Python 3.7 or higher
- Google AI API key (Gemini)

### 2. Installation

1. **Clone or create the project directory:**
   ```bash
   mkdir ai-text-to-image
   cd ai-text-to-image
   ```

2. **Create the following directory structure:**
   ```
   ai-text-to-image/
   ├── app.py
   ├── requirements.txt
   ├── templates/
   │   └── index.html
   └── static/
       └── generated_images/
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### 3. Get Google AI API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the API key

### 4. Configure API Key

Open `app.py` and replace `YOUR_GEMINI_API_KEY_HERE` with your actual API key:

```python
GEMINI_API_KEY = "your-actual-api-key-here"
```

### 5. Set Up Image Generation API

**Important:** The current implementation includes a placeholder for image generation. You need to integrate with an actual image generation service:

#### Option A: OpenAI DALL-E
```bash
pip install openai
```

Replace the `generate_image_with_api` function with:
```python
import openai

def generate_image_with_api(prompt):
    try:
        client = openai.OpenAI(api_key="your-openai-api-key")
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            n=1,
        )
        
        image_url = response.data[0].url
        image_response = requests.get(image_url)
        return image_response.content
    except Exception as e:
        print(f"Error generating image: {e}")
        return None
```

#### Option B: Stability AI
```bash
pip install stability-sdk
```

#### Option C: Replicate API
```bash
pip install replicate
```

### 6. Run the Application

```bash
python app.py
```

Visit `http://localhost:5000` in your browser.

## Usage

1. **Enter a text description** in the textarea
2. **Click "Generate Image"** to create your image
3. **View results** showing both original text and enhanced prompt
4. **Browse history** of previously generated images

## Project Structure

```
ai-text-to-image/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Web interface
├── static/
│   └── generated_images/ # Stored generated images
└── README.md             # This file
```

## API Endpoints

- `GET /` - Main web interface
- `POST /generate` - Generate image from text
- `GET /history` - Get list of generated images

## Customization

### Styling
Modify the CSS in `templates/index.html` to change the appearance.

### Prompt Enhancement
Modify the `enhancement_prompt` in the `generate_image_prompt` function to change how Gemini enhances user prompts.

### Image Generation
Replace the `generate_image_with_api` function to use your preferred image generation service.

## Troubleshooting

### Common Issues

1. **"Invalid API key" error**
   - Make sure your Gemini API key is correct
   - Check that the API key has proper permissions

2. **Image generation returns placeholder**
   - The default implementation creates placeholder images
   - You need to integrate with a real image generation API

3. **Port already in use**
   - Change the port in `app.py`: `app.run(debug=True, port=5001)`

4. **Missing templates directory**
   - Make sure to create the `templates/` directory
   - Ensure `index.html` is inside the templates folder

### Dependencies Issues
```bash
# If you encounter installation issues, try:
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.