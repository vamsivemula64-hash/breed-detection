import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import time
import random
import cv2
import numpy as np
import tempfile
import os

# Example labels (replace with real breed labels)
BREEDS = ["Sahiwal", "Gir", "Tharparkar", "Red Sindhi",
          "Murrah", "Surti", "Jaffarabadi", "Jersey", "Holstein"]

st.set_page_config(page_title="Breed Recognition", layout="centered")
st.title("🐄 Breed Recognition Demo")
st.markdown("Upload an image or video of cattle/buffalo and get predicted breeds.")

uploaded = st.file_uploader("📁 Upload image or video", type=["jpg", "jpeg", "png", "mp4"])

def generate_predictions(n=3):
    preds = random.sample(BREEDS, n)
    confidences = [round(random.uniform(80, 99.9), 2) for _ in range(n)]
    return list(zip(preds, confidences))

def overlay_text_on_image(img: Image.Image, preds_conf):
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    x, y = 10, 10
    for breed, conf in preds_conf:
        text = f"{breed}: {conf}%"
        # Draw rectangle background
        text_size = draw.textsize(text, font=font)
        draw.rectangle([x, y, x + text_size[0] + 6, y + text_size[1] + 4], fill=(0, 128, 255, 180))
        # Draw text
        draw.text((x + 3, y + 2), text, fill="white", font=font)
        y += text_size[1] + 10
    return img

def overlay_text_on_frame(frame, preds_conf):
    # frame is a numpy array (OpenCV BGR)
    y = 30
    for breed, conf in preds_conf:
        text = f"{breed}: {conf}%"
        # Draw background rectangle for text
        (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.rectangle(frame, (10, y - h - 5), (10 + w + 10, y + 5), (0, 128, 255), -1)
        cv2.putText(frame, text, (15, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        y += h + 20
    return frame

if uploaded:
    file_type = uploaded.type

    if "image" in file_type:
        img = Image.open(uploaded).convert("RGB")
        st.info("🔍 Analyzing image...")
        time.sleep(1)  # simulate delay

        preds = generate_predictions(3)
        img_overlay = overlay_text_on_image(img.copy(), preds)

        st.image(img_overlay, caption="📷 Uploaded Image with Predictions", use_column_width=True)

    elif "video" in file_type:
        # Save video temporarily to process frames
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tfile.write(uploaded.read())
        tfile.close()

        cap = cv2.VideoCapture(tfile.name)
        ret, frame = cap.read()
        cap.release()

        if not ret:
            st.error("❌ Could not read video.")
        else:
            st.info("🔍 Analyzing video...")
            time.sleep(2)  # simulate delay

            preds = generate_predictions(3)
            frame = overlay_text_on_frame(frame, preds)
            # Convert BGR to RGB for PIL and Streamlit display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)

            st.image(img, caption="Video First Frame with Predictions")

            # Also show original video
            st.video(tfile.name)

        # Clean up temp file
        os.unlink(tfile.name)

    else:
        st.error("❌ Unsupported file format.")
