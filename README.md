# 🌿 BlendBreaker
### AI-Powered Forest Camouflage Detection and Segmentation

BlendBreaker is an AI-powered computer vision application designed to detect and segment camouflaged objects in forest and natural environments. It uses trained YOLO models to identify objects that visually blend into their surroundings and generate visual predictions through object detection and segmentation.

The project combines a React-based web interface, a FastAPI backend, deep-learning inference, and a database-backed user management system to provide an interactive platform for camouflaged object analysis.

<p align="center">
  <strong>Computer Vision · Deep Learning · Object Detection · Image Segmentation</strong>
</p>

---

## 📌 Table of Contents

- [Project Overview](#-project-overview)
- [Objectives](#-objectives)
- [Key Features](#-key-features)
- [How It Works](#-how-it-works)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Dataset Preparation](#-dataset-preparation)
- [Image Augmentation](#-image-augmentation)
- [CVAT Annotation](#-cvat-annotation)
- [Database Design](#-database-design)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Model Configuration](#-model-configuration)
- [API Documentation](#-api-documentation)
- [Applications](#-potential-applications)
- [Future Enhancements](#-future-enhancements)
- [Contributors](#-contributors)

---

## 🎯 Project Overview

Camouflaged objects are difficult to identify because their colors, textures, patterns, and shapes closely resemble the surrounding environment.

Traditional object detection systems may struggle with these objects because of their low visual contrast and complex backgrounds.

BlendBreaker addresses this challenge using deep-learning-based computer vision techniques.

The application provides two prediction modes:

**1. Object Detection**

- Identifies camouflaged objects in an uploaded image.
- Localizes detected objects using bounding boxes.
- Displays prediction confidence.
- Generates an annotated output image.

**2. Image Segmentation**

- Identifies the camouflaged object.
- Generates a pixel-level segmentation mask.
- Produces a visual mask overlay on the original image.
- Displays the processed prediction result.

The application also provides user authentication, prediction history, profile management, administrative functionality, and history restoration workflows.

## 🎯 Objectives

- Develop an AI-based system for detecting camouflaged objects in forest environments.
- Localize hidden objects using bounding-box detection.
- Generate segmentation masks for pixel-level object identification.
- Prepare and augment image datasets for model development.
- Create accurate detection and segmentation annotations.
- Integrate trained deep-learning models into a web application.
- Maintain user-specific prediction history.
- Provide administrative management and data restoration functionality.

---

## ✨ Key Features

### 1. User Authentication and Account Management

- User registration and login.
- JWT-based authentication.
- Protected application functionality.
- User profile management.
- Role-based access structure.

### 2. AI-Powered Object Detection

- Upload an image for analysis.
- Run trained YOLO detection models.
- Identify camouflaged objects.
- Display bounding boxes around detected objects.
- Show prediction confidence.
- Generate an annotated output image.

### 3. Image Segmentation

- Run a trained YOLO segmentation model.
- Generate binary segmentation masks.
- Highlight detected object regions.
- Display the segmentation overlay.
- Return the processed image and mask.

### 4. User Dashboard

- Dedicated user dashboard.
- Access to detection and segmentation functionality.
- Navigation through the application's features.
- Access to previous prediction records.

### 5. Prediction History

- Store prediction information.
- Maintain user-specific prediction records.
- View previous predictions.
- Preserve original and processed image information where available.
- Maintain detection confidence and prediction type.

### 6. Admin Panel

- Dedicated administrative interface.
- User management functionality.
- Access to administrative operations.
- Administrative activity tracking.
- Management of archived records and restoration workflows.

### 7. Backup and Restore Management

- Archive deleted user records.
- Preserve deleted prediction-history records.
- Maintain backup information.
- Allow users to submit history restoration requests.
- Support administrative review and approval workflows.

---

## ⚙️ How It Works

The application follows a client-server architecture.

1. The user registers or logs in.
2. The frontend communicates with the FastAPI backend.
3. The authenticated user selects detection or segmentation mode.
4. The user uploads an image.
5. The backend validates the image and processes it using the corresponding trained YOLO model.
6. The model generates prediction results.
7. OpenCV processes the output image and segmentation mask where applicable.
8. The frontend displays the prediction result.
9. Prediction information is maintained through the application's history functionality.

### Prediction Workflow

```mermaid
flowchart TD
    A[User Login] --> B[User Dashboard]
    B --> C[Select Prediction Mode]
    C --> D[Upload Image]
    D --> E{Select Mode}
    E -->|Detection| F[YOLO Detection Model]
    E -->|Segmentation| G[YOLO Segmentation Model]
    F --> H[Bounding Box and Confidence]
    G --> I[Segmentation Mask]
    H --> J[Processed Image]
    I --> J
    J --> K[Display Prediction Result]
    K --> L[Save Prediction History]
```

---

## 🏗️ System Architecture

BlendBreaker uses a modular architecture with separate frontend, backend, model inference, and database responsibilities.

```mermaid
flowchart TB
    U[User] --> FE[React Frontend]
    FE --> API[FastAPI Backend]

    API --> AUTH[Authentication Module]
    API --> DET[Detection Service]
    API --> SEG[Segmentation Service]
    API --> HIST[History Management]
    API --> ADMIN[Admin and Restore Services]

    DET --> DM[Trained Detection Weights]
    SEG --> SM[Trained Segmentation Weights]

    DET --> CV[OpenCV Processing]
    SEG --> CV

    AUTH --> DB[(SQLite Database)]
    HIST --> DB
    ADMIN --> DB

    CV --> API
    API --> FE
```

### Architecture Components

| Component | Responsibility |
|---|---|
| React Frontend | User interface and interaction |
| FastAPI Backend | API handling and application logic |
| Authentication Module | User authentication and authorization |
| Detection Service | YOLO-based object detection |
| Segmentation Service | YOLO-based image segmentation |
| OpenCV | Image processing and mask generation |
| SQLAlchemy | Database ORM and data management |
| SQLite | Persistent application storage |

---

## 🛠️ Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| React.js | Component-based user interface |
| Vite | Frontend development and build tool |
| JavaScript | Application functionality |
| Axios | HTTP communication |
| React Router | Client-side navigation |
| Tailwind CSS | UI styling |
| Lucide React | Interface icons |

### Backend

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| SQLAlchemy | Database ORM |
| Pydantic | Request and data validation |
| JWT | Token-based authentication |
| bcrypt | Password hashing |
| Uvicorn | ASGI server |

### AI and Computer Vision

| Technology | Purpose |
|---|---|
| Ultralytics YOLO | Object detection and segmentation |
| PyTorch | Deep-learning model execution |
| OpenCV | Image processing |
| NumPy | Numerical operations |

### Database

- SQLite
- SQLAlchemy ORM

### Development Tools

- Visual Studio Code
- Git and GitHub
- CVAT (Computer Vision Annotation Tool)
- Jupyter Notebook

---

## 🖼️ Dataset Preparation

Dataset preparation is an important part of the BlendBreaker development process because model performance depends on image quality, diversity, annotation accuracy, and dataset consistency.

The project dataset preparation workflow involved:

- Collecting and organizing camouflaged-object images.
- Inspecting images and available ground-truth annotations.
- Checking image and annotation consistency.
- Preparing data for object detection and segmentation.
- Organizing training and testing data.
- Reviewing annotations and preparing model-compatible labels.

### Dataset Distribution

The dataset preparation documentation records the following distribution:

| Dataset Split | Number of Images |
|---|---:|
| Training | 2,253 |
| Testing | 1,537 |
| **Total** | **3,790** |

### Dataset Categories

- Amphibian
- Flying
- Terrestrial

*These figures describe the documented dataset preparation work; they are not a claim that the complete dataset is included in this GitHub repository.*

---

## 🔄 Image Augmentation

Image augmentation was used to increase training-image diversity and improve the model's ability to handle visual variations in forest environments.

The implemented augmentation operations include:

| Augmentation | Description |
|---|---|
| Horizontal Flip | Mirrors an image horizontally |
| Brightness Adjustment | Changes image brightness |
| Contrast Adjustment | Changes image contrast |
| Combined Augmentation | Applies horizontal flip, brightness, and contrast together |

### Augmentation Parameters

- Brightness factor: 0.85–1.15
- Contrast factor: 0.85–1.15
- Random seed: 42

### Annotation Preservation

Annotations must remain aligned with their corresponding augmented images.

For horizontal flipping:

- YOLO bounding-box horizontal coordinates are transformed using `x' = 1 - x`.
- Bounding-box vertical coordinates and dimensions remain unchanged.
- Segmentation polygon horizontal coordinates are flipped.
- Ground-truth masks are flipped spatially.

Brightness and contrast adjustments do not change object coordinates or mask geometry.

An augmentation manifest was also used to record the source image, generated variant, and transformation parameters.

---

## 🏷️ CVAT Annotation

CVAT (Computer Vision Annotation Tool) was used for preparing and reviewing object annotations.

Two annotation types were considered for the project:

### 1. Bounding Box Annotation

Used for object detection.

- Draws rectangular boxes around camouflaged objects.
- Defines object location.
- Supports YOLO detection-format labels.

### 2. Polygon Annotation

Used for image segmentation.

- Defines the object's boundary using polygon points.
- Provides more detailed object-region information.
- Supports YOLO segmentation-format labels.

### Detection vs Segmentation

| Object Detection | Image Segmentation |
|---|---|
| Identifies object location | Identifies object region |
| Uses bounding boxes | Uses pixel-level masks |
| Provides rectangular localization | Provides detailed object boundaries |
| YOLO detection labels | YOLO segmentation labels |

---

## 🗄️ Database Design

BlendBreaker uses SQLite with SQLAlchemy ORM for application data management.

The current SQLAlchemy models define the following six database tables:

| Table | Purpose |
|---|---|
| `users` | Stores user account and authentication information |
| `history` | Stores prediction history and associated image information |
| `user_backup` | Preserves archived user records |
| `history_backup` | Stores archived prediction-history records |
| `admin_activity` | Records administrative activities |
| `history_restore_requests` | Maintains user history restoration requests and their review status |

### Important Database Fields

**users**
- User ID
- Name
- Email
- Gender
- Hashed password
- Role
- Account deletion status
- Creation timestamp

**history**
- History ID
- User ID
- Email
- Image data
- Confidence
- Prediction type
- Original image data
- Result image data
- Mask data
- Bounding-box information
- Detection timestamp

**history_backup**
- Backup ID
- Original history ID
- User ID
- Archived image and prediction information
- Backup reason
- Restore status
- Archive timestamp

**history_restore_requests**
- Request ID
- Backup ID
- User ID
- Request status
- Request timestamp
- Reviewer information
- Administrative remarks

The database initialization uses SQLAlchemy's `Base.metadata.create_all()` to create missing tables while preserving existing tables and records.

The default SQLite database location is:

```text
backend/blendbreaker.db
```

---

## 📁 Project Structure

The repository is organized into separate frontend and backend applications.

```text
BlendBreaker/
│
├── backend/
│   │
│   ├── app/
│   │   ├── auth.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   │
│   │   ├── routes/
│   │   │   ├── auth_routes.py
│   │   │   ├── prediction_routes.py
│   │   │   ├── history_routes.py
│   │   │   ├── admin_routes.py
│   │   │   └── restore_routes.py
│   │   │
│   │   ├── services/
│   │   │   ├── detection.py
│   │   │   ├── segmentation.py
│   │   │   └── history.py
│   │   │
│   │   └── models/
│   │       ├── detection/
│   │       │   └── best.pt
│   │       │
│   │       └── segmentation/
│   │           └── best.pt
│   │
│   ├── migrate_database.py
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   │
│   ├── src/
│   │   ├── components/
│   │   │   ├── DashboardLayout.jsx
│   │   │   └── Sidebar.jsx
│   │   │
│   │   ├── context/
│   │   │   └── AuthContext.jsx
│   │   │
│   │   ├── pages/
│   │   │   ├── Login.jsx
│   │   │   ├── Detect.jsx
│   │   │   ├── History.jsx
│   │   │   ├── UserDashboard.jsx
│   │   │   ├── AdminPanel.jsx
│   │   │   ├── Profile.jsx
│   │   │   └── RestoreHistory.jsx
│   │   │
│   │   ├── services/
│   │   │   └── api.js
│   │   │
│   │   └── App.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

*The structure above highlights the principal application files. Additional supporting files and assets may exist in the local development environment.*

---

## 🚀 Installation and Setup

Follow these steps to run BlendBreaker locally.

### Prerequisites

Install the following:

- Python 3.10 or later
- Node.js and npm
- Git
- Visual Studio Code

### 1. Clone the Repository

```bash
git clone https://github.com/palakk10/BlendBreaker.git
```

Navigate into the project:

```bash
cd BlendBreaker
```

### 2. Backend Setup

Open a terminal and navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Model Weights

Ensure the trained model files are available at:

```text
backend/models/detection/best.pt
backend/models/segmentation/best.pt
```

The application loads the detection and segmentation models from these locations.

If the trained weights are not available, the corresponding prediction functionality will not run.

### 4. Run the Backend

From the `backend` directory:

```bash
python main.py
```

The backend will run at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

### 6. Access the Application

Open the frontend URL in your browser:

```text
http://localhost:5173
```

Ensure both the frontend and backend servers are running while using the application.

---

## 🔌 API Documentation

BlendBreaker provides REST API functionality through FastAPI.

### Available API Modules

| Module | Responsibility |
|---|---|
| Authentication | User registration and login |
| Prediction | Image upload, detection and segmentation |
| History | Prediction-history management |
| Administration | Administrative operations |
| Restoration | History restoration and approval requests |

### Prediction Endpoint

| Method | Endpoint | Description |
|---|---|---|
| POST | `/predict` | Processes an uploaded image using the selected prediction mode |

The prediction endpoint accepts:

- `file`: Uploaded image.
- `mode`: `detection` or `segmentation`.

Supported image formats:

- JPG
- JPEG
- PNG
- WEBP
- BMP

Maximum upload size: 10 MB.

### API Response

The prediction response can include:

- Prediction status
- Confidence percentage
- Bounding-box coordinates
- Segmentation mask (when applicable)
- Processed image data

### Interactive API Testing

FastAPI provides an interactive Swagger interface:

```text
http://127.0.0.1:8000/docs
```

---

## 🌍 Potential Applications

BlendBreaker explores computer vision techniques that can support applications such as:

- Wildlife monitoring and observation.
- Forest surveillance.
- Biodiversity and conservation research.
- Camouflaged animal identification.
- Environmental image analysis.
- Search and rescue research.

These are potential application areas, not claims of an already deployed operational system.

---

## 🔮 Future Enhancements

- Improve detection performance on difficult camouflage patterns.
- Expand the dataset with more diverse forest environments.
- Evaluate additional deep-learning architectures.
- Improve segmentation accuracy and boundary refinement.
- Add detailed camouflage difficulty analysis.
- Introduce Grad-CAM-based model interpretability.
- Add more advanced prediction analytics and reporting.
- Explore real-time video and drone-based image processing.

---
## 📌 Project Status

BlendBreaker is an actively developed academic project combining computer vision model inference with a full-stack web application.

The repository includes the frontend, backend, prediction services, authentication, database models, administrative features, and restoration workflows.

---

## 📄 License

This repository is intended for academic, educational, and research purposes.

A formal open-source license should be added before redistributing or reusing the project under specific license terms.

---

<p align="center">
  <strong>BlendBreaker — Detecting What Nature Hides. 🌿</strong>
</p>