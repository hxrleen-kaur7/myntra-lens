import os
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration

IMAGE_FOLDER = "sample_images"
VALID_EXTENSIONS = (".jpg", ".jpeg", ".png")

def main():
    if not os.path.isdir(IMAGE_FOLDER):
        print(f"Couldn't find a '{IMAGE_FOLDER}' folder.")
        return

    images = [f for f in os.listdir(IMAGE_FOLDER) if f.lower().endswith(VALID_EXTENSIONS)]
    if not images:
        print(f"No images found in '{IMAGE_FOLDER}'.")
        return

    print("Loading BLIP model...")
    processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

    print(f"\nFound {len(images)} image(s). Generating captions...\n")
    for filename in images:
        path = os.path.join(IMAGE_FOLDER, filename)
        image = Image.open(path).convert("RGB")
        inputs = processor(image, return_tensors="pt")
        output = model.generate(**inputs, max_new_tokens=50)
        caption = processor.decode(output[0], skip_special_tokens=True)
        print(f"{filename}\n  -> {caption}\n")

if __name__ == "__main__":
    main()