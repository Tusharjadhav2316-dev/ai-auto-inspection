import streamlit as st
import os
import subprocess
import json
import sys
from PIL import Image



# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="AI Auto Inspection System",
    layout="wide"
)

st.title("🏭 AI Auto Inspection – Vision Based Quality Check")
st.markdown("**Backend-driven, calibrated inspection system**")

# --------------------------------------------------
# IMAGE UPLOAD
# --------------------------------------------------
st.header("1️⃣ Upload Vision Image")

uploaded_image = st.file_uploader(
    "Upload part image (PNG / JPG)",
    type=["png", "jpg", "jpeg"]
)

if uploaded_image:
    os.makedirs("data/images", exist_ok=True)

    image_path = "data/images/streamlit_image.png"
    with open(image_path, "wb") as f:
        f.write(uploaded_image.read())

    st.success("Image uploaded successfully")
    st.image(Image.open(image_path), caption="Input Image", width=400)

    # --------------------------------------------------
    # RUN BACKEND
    # --------------------------------------------------
    st.header("2️⃣ Run Inspection")

    if st.button("▶ Run Inspection"):
        with st.spinner("Running inspection pipeline..."):
            try:
                env = os.environ.copy()
                env["PYTHONPATH"] = os.getcwd()

                subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "src.main",
                        "--image",
                        image_path
                    ],
                    check=True,
                    cwd=os.getcwd(),
                    env=env
                )

            except subprocess.CalledProcessError as e:
                st.error("Backend execution failed. Check terminal.")
                st.stop()

        st.success("Inspection completed")

        # --------------------------------------------------
        # LOAD RESULTS
        # --------------------------------------------------
        results_path = "outputs/results.json"
        if not os.path.exists(results_path):
            st.error("Results not found")
            st.stop()

        with open(results_path) as f:
            results = json.load(f)

        # --------------------------------------------------
        # SHOW NUMERIC RESULTS
        # --------------------------------------------------
        st.header("3️⃣ Inspection Results")

        col1, col2, col3 = st.columns(3)
        col1.metric("Nominal (mm)", results["nominal_mm"])
        col2.metric("Measured (mm)", results["measured_mm"])
        col3.metric("Result", results["result"])

        st.write(f"**Deviation:** {results['deviation_mm']} mm")
        st.write(f"**Deviation %:** {results['deviation_percent']} %")

        # --------------------------------------------------
        # SHOW VISUAL OUTPUTS
        # --------------------------------------------------
        st.header("4️⃣ Visual Inspection Stages")

        visual_dir = "outputs/visuals"
        visual_files = [
            ("Raw Image", "1_raw.png"),
            ("Grayscale", "2_gray.png"),
            ("Edges", "3_edges.png"),
            ("Contours", "4_contours.png"),
            ("Final Result", "5_result.png")
        ]

        cols = st.columns(len(visual_files))

        for col, (title, file) in zip(cols, visual_files):
            path = os.path.join(visual_dir, file)
            if os.path.exists(path):
                col.image(Image.open(path), caption=title)
            else:
                col.warning(f"{file} not found")

else:
    st.info("Please upload an image to begin inspection")
