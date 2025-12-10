# Setup Instructions

Follow these steps to set up and run the Performa application locally.

## Prerequisites

- **Python** (3.8 or higher)
- **Node.js** (16 or higher) and **npm**

## Backend Setup

1. **Navigate to the backend directory:**

    ```bash
    cd backend
    ```

2. **Create a virtual environment (optional but recommended):**

    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # macOS/Linux
    source venv/bin/activate
    ```

3. **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

    *(Note: Ensure `requirements.txt` includes `fastapi`, `uvicorn`, `python-dotenv`, `openai`, `pydantic`)*

4. **Configure Environment Variables:**
    - Create a `.env` file in the `backend/app/core/` directory (or check `backend/.env` if configured globally).
    - Add your API keys:

        ```env
        API_KEY=your_api_key_here
        BASE_URL=https://api.groq.com/openai/v1  # or your provider's URL
        MODEL_NAME=llama-3.1-70b-versatile     # or your preferred model
        ```

5. **Run the Server:**

    ```bash
    python main.py
    ```

    The backend will start at `http://localhost:8001`.

## Frontend Setup

1. **Navigate to the frontend directory:**

    ```bash
    cd frontend
    ```

2. **Install dependencies:**

    ```bash
    npm install
    ```

3. **Run the Development Server:**

    ```bash
    npm run dev
    ```

    The frontend will start at `http://localhost:5173`.

## Verify Connection

1. Open your browser and go to `http://localhost:5173`.
2. Ensure the backend is running on port `8001`.
3. Try sending a message in the chat interface.
