import base64
import requests
import streamlit as st

from prompt import build_prompt
from validation import validate_analysis

st.set_page_config(page_title="Screenshot UI Explainer", page_icon="🔎")

st.title("Screenshot UI Explainer")
st.write("Upload a screenshot to identify visible UI controls.")

model = st.sidebar.text_input("Ollama model", "llava:latest")
uploaded = st.file_uploader(
    "Upload screenshot",
    type=["png", "jpg", "jpeg", "webp"]
)

if uploaded:
    image = uploaded.getvalue()
    st.image(image, use_container_width=True)

    if st.button("Analyze Screenshot"):
        try:
            payload = {
                "model": model,
                "stream": False,
                "format": "json",
                "messages": [{
                    "role": "user",
                    "content": build_prompt(),
                    "images": [
                        base64.b64encode(image).decode("utf-8")
                    ]
                }]
            }

            response = requests.post(
                "http://localhost:11434/api/chat",
                json=payload,
                timeout=180
            )
            response.raise_for_status()

            raw = response.json()["message"]["content"]
            result = validate_analysis(raw)

            st.success("Analysis completed!")

            st.subheader(result.page_type or "Unknown page")

            for control in result.controls:
                st.write("###", control.name)
                st.write("Type:", control.type)
                st.write(control.description)
                st.write("Certainty:", control.certainty)

            st.json(result.model_dump())

        except Exception as error:
            st.error(f"Analysis failed: {error}")
