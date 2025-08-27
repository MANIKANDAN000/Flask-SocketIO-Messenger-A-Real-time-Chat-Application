from flask import session
from flask_socketio import emit, join_room, leave_room
from flask_login import current_user
from . import socketio
from collections import defaultdict

# A dictionary to store users in each room
# Note: This is not scalable for multiple server processes.
# For production, a shared store like Redis would be needed.
ROOM_USERS = defaultdict(list)

@socketio.on('join')
def on_join(data):
    username = current_user.username
    room = data['room']
    
    # Add user to our tracking dictionary
    if username not in ROOM_USERS[room]:
        ROOM_USERS[room].append(username)
    
    join_room(room)
    
    # Announce that a user has entered the room
    emit('status', {'msg': f'{username} has entered the room.'}, room=room)
    
    # Update the user list for everyone in the room
    emit('update_user_list', {'users': ROOM_USERS[room]}, room=room)

@socketio.on('text')
def on_text(data):
    room = data['room']
    # Broadcast the message to all clients in the room
    emit('message', {
        'username': current_user.username, 
        'msg': data['msg']
    }, room=room)

@socketio.on('typing')
def on_typing(data):
    room = data['room']
    # Broadcast to all other users in the room
    emit('user_typing', {'username': current_user.username}, room=room, include_self=False)

@socketio.on('disconnect')
def on_disconnect():
    # Find which room the user was in and remove them
    for room, users in ROOM_USERS.items():
        if current_user.username in users:
            users.remove(current_user.username)
            leave_room(room)
            
            # Announce that a user has left
            emit('status', {'msg': f'{current_user.username} has left the room.'}, room=room)
            
            # Update user list for the remaining users
            emit('update_user_list', {'users': users}, room=room)
            break