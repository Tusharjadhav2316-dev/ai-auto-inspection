# AI Auto Inspection – Drawing to Vision Code

**AI Cup 2026 Project by Team AIvengers**

---

## Project Overview

AI Auto Inspection is a vision-based automated inspection system designed to verify manufactured parts against engineering specifications.

The system demonstrates how technical drawings, calibrated computer vision, and tolerance logic can be combined to automate quality inspection.

### Core Capabilities
- Vision-based dimensional measurement
- Pixel-to-millimeter calibration
- Tolerance validation (PASS / FAIL)
- Visual inspection stages for traceability
- Streamlit-based user interface

---

## Team AIvengers

### Team Members
- Shravani Sanjaykumar Katkar  
- Sameer Saiphansab Mulla  
- Shriyash Rajshekhar Birajdar  
- Tushar Dattatray Jadhav  
- Amina Firoz Saudagar  
- Saish Prakash Ugale  

### Mentors
- Vinay Kumar  
- Jens Huckle  
- Mrunmayee Vishwas Phadke  

---

## Project Structure
 # AI Auto Inspection – Drawing to Vision Code

**AI Cup 2026 Project by Team AIvengers**

---

## Project Overview

AI Auto Inspection is a vision-based automated inspection system designed to verify manufactured parts against engineering specifications.

The system demonstrates how technical drawings, calibrated computer vision, and tolerance logic can be combined to automate quality inspection.

### Core Capabilities
- Vision-based dimensional measurement
- Pixel-to-millimeter calibration
- Tolerance validation (PASS / FAIL)
- Visual inspection stages for traceability
- Streamlit-based user interface

---

## Team AIvengers

### Team Members
- Shravani Sanjaykumar Katkar  
- Sameer Saiphansab Mulla  
- Shriyash Rajshekhar Birajdar  
- Tushar Dattatray Jadhav  
- Amina Firoz Saudagar  
- Saish Prakash Ugale  

### Mentors
- Vinay Kumar  
- Jens Huckle  
- Mrunmayee Vishwas Phadke  

---

## Project Structure
ai-auto-inspection/
├── app.py # Streamlit UI
├── data/
│ ├── drawings/ # Technical drawing PDFs (future scope)
│ └── images/ # Vision images of parts
├── outputs/
│ ├── visuals/ # Visual inspection stages
│ └── results.json # Inspection output
├── src/
│ ├── decision_engine/ # Tolerance & decision logic
│ ├── image_analysis/ # Calibration & measurement
│ └── main.py # Core inspection pipeline
├── requirements.txt # Deployment dependencies
└── README.md


---

## Current Functionality

### Vision-Based Inspection
- Image preprocessing and edge detection
- Contour-based feature measurement
- Deterministic measurement pipeline

### Calibration
- Known-distance calibration (pixels → mm)
- Stored calibration metadata

### Tolerance Validation
- Nominal dimension comparison
- PASS / FAIL decision logic
- Deviation and percentage error reporting

### Visual Outputs
- Raw image
- Grayscale image
- Edge detection
- Contour detection
- Final annotated inspection result

### User Interface
- Streamlit-based UI
- Image upload
- One-click inspection
- Mobile-friendly interface

---

## How to Run Locally

### 1. Clone Repository
cd ai-auto-inspection


### 2. Create Virtual Environment


python -m venv venv
venv\Scripts\activate


### 3. Install Dependencies


pip install -r requirements.txt


### 4. Run Application


streamlit run app.py


---

## Technical Notes

### Calibration Principle
All measurements are derived using a calibration factor (pixels per millimeter) obtained from a known reference dimension in the image.

### PASS / FAIL Logic
A part is considered PASS if:


nominal - tolerance ≤ measured ≤ nominal + tolerance


Otherwise, it is flagged as FAIL with deviation reported.

---

## Development Roadmap

### Phase 1 – Completed
- Vision-based measurement
- Calibration pipeline
- Tolerance checking
- Visual inspection stages
- Streamlit UI

### Phase 2 – In Progress
- Drawing (PDF) parsing
- Symbol-based relevance detection
- Automated dimension extraction

### Phase 3 – Planned
- ROI detection from drawings
- Perspective correction
- Advanced inspection rules

---

## Future Scope
- OCR-based drawing interpretation
- Automated drawing-to-image mapping
- ML-based feature detection
- Streamlit Cloud deployment

---

## License

Confidential – TE Connectivity  
© 2025–2026 TE Connectivity. All rights reserved.

---

**Last Updated:** January 2026