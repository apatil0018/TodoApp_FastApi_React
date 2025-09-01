import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";   // 👈 ye add karna mat bhoolna

function App() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState(localStorage.getItem("token") || null);
  const [todos, setTodos] = useState([]);
  const [newTodo, setNewTodo] = useState("");
  const [editingId, setEditingId] = useState(null);
  const [editText, setEditText] = useState("");

  const API_URL = "http://127.0.0.1:8000";

  const handleRegister = async () => {
    try {
      await axios.post(`${API_URL}/register`, { username, password });
      alert("User registered successfully!");
    } catch (err) {
      alert(err.response?.data?.detail || "Error registering");
    }
  };

  const handleLogin = async () => {
    try {
      const res = await axios.post(
        `${API_URL}/login`,
        new URLSearchParams({
          username: username,
          password: password,
        }),
        { headers: { "Content-Type": "application/x-www-form-urlencoded" } }
      );
      setToken(res.data.access_token);
      localStorage.setItem("token", res.data.access_token);
    } catch (err) {
      alert(err.response?.data?.detail || "Login failed");
    }
  };

  const fetchTodos = async () => {
    if (!token) return;
    try {
      const res = await axios.get(`${API_URL}/todos/`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setTodos(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const addTodo = async () => {
    if (!newTodo.trim()) return;
    try {
      await axios.post(
        `${API_URL}/todos/`,
        { title: newTodo },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setNewTodo("");
      fetchTodos();
    } catch (err) {
      console.error(err);
    }
  };

  const toggleTodo = async (id) => {
    try {
      await axios.put(`${API_URL}/todos/${id}`, {}, {
        headers: { Authorization: `Bearer ${token}` },
      });
      fetchTodos();
    } catch (err) {
      console.error(err);
    }
  };

  const deleteTodo = async (id) => {
    try {
      await axios.delete(`${API_URL}/todos/${id}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      fetchTodos();
    } catch (err) {
      console.error(err);
    }
  };

  const updateTodo = async (id) => {
    try {
      await axios.put(`${API_URL}/todos/${id}`, { title: editText }, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setEditingId(null);
      setEditText("");
      fetchTodos();
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchTodos();
  }, [token]);

  return (
    <div className="container">
      <h1>🚀 FastAPI + React Todo App</h1>

      {!token ? (
        <div>
          <h2>Register / Login</h2>
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <button onClick={handleRegister}>Register</button>
          <button onClick={handleLogin}>Login</button>
        </div>
      ) : (
        <div>
          <h2>My Todos</h2>
          <button onClick={() => { setToken(null); localStorage.removeItem("token"); }}>Logout</button>

          <div style={{ marginTop: "10px" }}>
            <input
              type="text"
              placeholder="New todo"
              value={newTodo}
              onChange={(e) => setNewTodo(e.target.value)}
            />
            <button onClick={addTodo}>Add</button>
          </div>

          <div>
            {todos.map((todo) => (
              <div key={todo.id} className="todo-item">
                {editingId === todo.id ? (
                  <>
                    <input
                      type="text"
                      value={editText}
                      onChange={(e) => setEditText(e.target.value)}
                    />
                    <button onClick={() => updateTodo(todo.id)}>Save</button>
                    <button onClick={() => setEditingId(null)}>Cancel</button>
                  </>
                ) : (
                  <>
                    <span
                      className={`todo-title ${todo.completed ? "completed" : ""}`}
                      onClick={() => toggleTodo(todo.id)}
                    >
                      {todo.title}
                    </span>
                    <div>
                      <button
                        className="edit"
                        onClick={() => { setEditingId(todo.id); setEditText(todo.title); }}
                      >
                        ✏️ Edit
                      </button>
                      <button className="delete" onClick={() => deleteTodo(todo.id)}>🗑 Delete</button>
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
