# Stage 1: The Builder
# Use a full Python image to build our dependencies, which may require build tools.
FROM python:3.9-slim as builder

# Set the working directory
WORKDIR /usr/src/app

# Set environment variables
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing .pyc files.
# PYTHONUNBUFFERED: Ensures that Python output is sent straight to the terminal.
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Create and activate a virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy and install the requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---

# Stage 2: The Runner
# Use a slim Python image for a smaller final container size.
FROM python:3.9-slim

# Set the working directory
WORKDIR /usr/src/app

# Copy the virtual environment from the builder stage
COPY --from=builder /opt/venv /opt/venv

# Copy the application code
COPY ./app ./app
COPY run.py .

# Use a non-root user for security
RUN useradd --create-home appuser
USER appuser

# Make the virtual environment available to the new user
ENV PATH="/opt/venv/bin:$PATH"

# Expose the port the app runs on
EXPOSE 5000

# Define the command to run the application
# Use eventlet as the production-ready WSGI server
CMD ["python", "run.py"]

# Flask-SocketIO Messenger

![Flask-SocketIO](https://img.shields.io/badge/Flask-SocketIO-blue)
![Python](https://img.shields.io/badge/Python-3.9+-green.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

A real-time chat application built with Flask and Flask-SocketIO. This application allows multiple users to join different chat rooms and exchange messages instantly using WebSockets.

---

### Key Features

-   **Real-time Messaging:** Messages appear instantly without page refreshes.
-   **Multiple Chat Rooms:** Users can create new rooms or join existing ones from the lobby.
-   **User Authentication:** A simple registration and login system to manage user sessions.
-   **Active User List:** See who is currently in the chat room.
-   **Typing Indicators:** See when another user is typing a message.
-   **Persistent Data:** User accounts and room names are stored in a SQLite database.
-   **Containerized:** Ready to run with a single Docker command.

### Technology Stack

-   **Backend:** Flask, Flask-SocketIO, Flask-SQLAlchemy, Flask-Login
-   **WebSocket Server:** Eventlet
-   **Database:** SQLite
-   **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
-   **Containerization:** Docker

### Application Preview

*(Feel free to add a screenshot of your application here)*


---

## Getting Started

You can run this application in two ways: using Docker (recommended for ease of use) or setting it up locally for development.

### Method 1: Running with Docker (Recommended)

This method packages the application and its dependencies into a single container. It's the quickest way to get the messenger up and running.

#### Prerequisites

-   [Docker Desktop](https://www.docker.com/products/docker-desktop) installed and running on your machine.

#### Steps

1.  **Clone the Repository**
    ```sh
    git clone https://github.com/your-username/flask-socketio-messenger.git
    cd flask-socketio-messenger
    ```

2.  **Build the Docker Image**
    Open your terminal in the project's root directory (where the `Dockerfile` is located) and run the following command. This will build the Docker image and tag it as `flask-messenger`.
    ```sh
    docker build -t flask-messenger .
    ```

3.  **Run the Docker Container**
    Now, run the image you just built. This command starts the container in detached mode, maps the port, and creates a volume to persist the database.

    ```sh
    docker run -d -p 5000:5000 --name messenger-app -v chat_data:/usr/src/app/instance flask-messenger
    ```
    
    **Command Breakdown:**
    -   `-d`: Runs the container in the background (detached mode).
    -   `-p 5000:5000`: Maps port `5000` of your host machine to port `5000` inside the container.
    -   `--name messenger-app`: Assigns a memorable name to your container.
    -   `-v chat_data:/usr/src/app/instance`: **(Important!)** This creates a Docker volume named `chat_data` and mounts it to the `/usr/src/app/instance` directory inside the container. This ensures that your SQLite database (`chat.db`) persists even if you remove and recreate the container.
    -   `flask-messenger`: The name of the image to run.

4.  **Access the Application**
    Open your web browser and navigate to: **http://localhost:5000**

5.  **Stopping and Removing the Container**
    -   To stop the container: `docker stop messenger-app`
    -   To start it again: `docker start messenger-app`
    -   To view logs: `docker logs messenger-app`
    -   To remove the container: `docker rm messenger-app` (Note: Your data will remain safe in the `chat_data` volume).

---

### Method 2: Local Development Setup (Without Docker)

Follow these steps if you want to run the application directly on your machine for development purposes.

#### Prerequisites

-   Python 3.8+
-   `pip` and `venv`

#### Steps

1.  **Clone the Repository**
    ```sh
    git clone https://github.com/your-username/flask-socketio-messenger.git
    cd flask-socketio-messenger
    ```

2.  **Create and Activate a Virtual Environment**
    -   **Windows:**
        ```sh
        python -m venv venv
        venv\Scripts\activate
        ```
    -   **macOS / Linux:**
        ```sh
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **Install Dependencies**
    ```sh
    pip install -r requirements.txt
    ```

4.  **Run the Application**
    ```sh
    python run.py
    ```
    The application will be running and accessible at **http://localhost:5000**.

### Project Structure

```
flask_socketio_messenger/
├── app/
│   ├── __init__.py         # Application factory and extension initialization
│   ├── events.py           # SocketIO event handlers
│   ├── models.py           # SQLAlchemy database models
│   ├── routes.py           # Flask routes and forms
│   ├── static/             # CSS and JavaScript files
│   └── templates/          # HTML templates
├── instance/
│   └── chat.db             # SQLite database file (created automatically)
├── venv/                   # Virtual environment folder
├── Dockerfile              # Instructions to build the Docker image
├── requirements.txt        # Python package dependencies
└── run.py                  # Main entry point to run the application
```

### How to Use the Application

1.  Navigate to the homepage. You will be redirected to the login page.
2.  **Register** a new user account.
3.  **Log in** with your new credentials.
4.  You will land in the **Lobby**. Here you can **create a new room** or join an existing one.
5.  To test the real-time functionality, open a second browser (or an incognito window), and log in with a different user. Join the same room and start chatting!

### Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue for any bugs or feature requests.

### License

This project is licensed under the MIT License. See the LICENSE file for details.
