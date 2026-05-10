import torch
from PIL import Image, ImageGrab
from transformers import AutoModelForCausalLM, AutoTokenizer

# Model constants
MID = "apple/FastVLM-0.5B"
IMAGE_TOKEN_INDEX = -200  # FastVLM special token for images

# Load tokenizer + model
tok = AutoTokenizer.from_pretrained(MID, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    MID,
    dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    device_map="auto",
    trust_remote_code=True,
)

VISION_PROMPT = """
Describe this image briefly and factually.
1. General scene, context or action (e.g., shopping cart, checkout page, meeting, shopping online, making a booking).
2. List key visible objects.
3. Extract any visible text, labels, or product names.

Keep the response concise, with minimal commentary.
"""

def describe_image(
    img: Image.Image, prompt: str = VISION_PROMPT) -> str:
    """Run FastVLM on a PIL image object and return description text."""

    # Build chat with <image>
    messages = [{"role": "user", "content": f"<image>\n{prompt}"}]
    rendered = tok.apply_chat_template(
        messages, add_generation_prompt=True, tokenize=False
    )
    pre, post = rendered.split("<image>", 1)

    # Tokenize text parts
    pre_ids = tok(pre, return_tensors="pt", add_special_tokens=False).input_ids
    post_ids = tok(post, return_tensors="pt", add_special_tokens=False).input_ids

    # Insert special IMAGE token
    img_tok = torch.tensor([[IMAGE_TOKEN_INDEX]], dtype=pre_ids.dtype)
    input_ids = torch.cat([pre_ids, img_tok, post_ids], dim=1).to(model.device)
    attention_mask = torch.ones_like(input_ids, device=model.device)

    # Preprocess image
    px = model.get_vision_tower().image_processor(images=img, return_tensors="pt")[
        "pixel_values"
    ]
    px = px.to(model.device, dtype=model.dtype)

    # Generate response
    with torch.no_grad():
        out = model.generate(
            inputs=input_ids,
            attention_mask=attention_mask,
            images=px,
            max_new_tokens=40,
            do_sample=False
        )

    return tok.decode(out[0], skip_special_tokens=True)


def describe_clipboard(prompt: str = "Describe this image.") -> str:
    """Grab image from clipboard and describe it."""
    img = ImageGrab.grabclipboard()
    if img is None:
        raise ValueError("No image found in clipboard.")
    return describe_image(img, prompt)


def grab_screen() -> Image.Image:
    """Grab a full-screen screenshot as a PIL image."""
    return ImageGrab.grab()
