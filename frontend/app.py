import streamlit as st
import requests

st.title("🎯 Meeting Notes Generator")

# Upload audio file
audio_file = st.file_uploader(
    "Upload your meeting audio (.mp3 or .wav)",
    type=["mp3", "wav"]
)

if audio_file:
    st.audio(audio_file)

    if st.button("Generate Notes"):
        # Send file to FastAPI backend
        files = {"file": (audio_file.name, audio_file, audio_file.type)}
        try:
            res = requests.post("http://localhost:8000/process/", files=files)
            res.raise_for_status()
            output = res.json()

            # Display results
            st.subheader("📝 Summary:")
            st.write(output["summary"])

            st.subheader("✅ Action Items:")
            st.write(output["action_items"])

            with st.expander("📄 Full Transcript"):
                st.text_area("Transcript", value=output["transcript"], height=300)

        except requests.RequestException as e:
            st.error(f"Error communicating with API: {e}")