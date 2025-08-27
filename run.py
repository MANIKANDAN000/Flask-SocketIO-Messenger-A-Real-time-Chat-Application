from app import create_app, socketio

app = create_app()

if __name__ == '__main__':
    # Use eventlet as the production-grade WebSocket server
    socketio.run(app, debug=True)