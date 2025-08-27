document.addEventListener('DOMContentLoaded', () => {
    // Connect to the WebSocket server
    const socket = io();
    const messagesContainer = document.getElementById('messages');
    let typingTimer;
    const typingIndicator = document.getElementById('typing-indicator');

    // When the connection is established, join the room
    socket.on('connect', () => {
        socket.emit('join', { room: ROOM_NAME });
    });

    // Handle incoming messages
    socket.on('message', data => {
        addMessage(data.username, data.msg);
    });

    // Handle status messages (user join/leave)
    socket.on('status', data => {
        const p = document.createElement('p');
        p.className = 'system-message';
        p.innerHTML = data.msg;
        messagesContainer.appendChild(p);
        scrollToBottom();
    });

    // Handle user list updates
    socket.on('update_user_list', data => {
        const userList = document.getElementById('user-list');
        userList.innerHTML = '';
        data.users.forEach(user => {
            const li = document.createElement('li');
            li.textContent = user;
            userList.appendChild(li);
        });
    });

    // Handle typing indicator
    socket.on('user_typing', data => {
        typingIndicator.textContent = `${data.username} is typing...`;
        clearTimeout(typingTimer);
        typingTimer = setTimeout(() => {
            typingIndicator.textContent = '';
        }, 3000); // Hide after 3 seconds of inactivity
    });

    // Handle form submission to send a message
    document.getElementById('message-form').addEventListener('submit', event => {
        event.preventDefault();
        const messageInput = document.getElementById('message-input');
        const message = messageInput.value.trim();
        if (message) {
            socket.emit('text', { room: ROOM_NAME, msg: message });
            messageInput.value = '';
        }
    });

    // Emit typing event when user types in the input
    document.getElementById('message-input').addEventListener('input', () => {
        socket.emit('typing', { room: ROOM_NAME });
    });

    // Function to add a message to the chat window
    function addMessage(username, message) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message');
        
        if (username === USERNAME) {
            messageDiv.classList.add('my-message');
        } else {
            messageDiv.classList.add('other-message');
        }

        const usernameP = document.createElement('p');
        usernameP.className = 'username';
        usernameP.textContent = username;

        const messageP = document.createElement('p');
        messageP.textContent = message;

        messageDiv.appendChild(usernameP);
        messageDiv.appendChild(messageP);

        messagesContainer.appendChild(messageDiv);
        scrollToBottom();
    }
    
    // Function to auto-scroll to the latest message
    function scrollToBottom() {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
});