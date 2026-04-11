import { Routes, Route, NavLink } from 'react-router-dom';
import { useState } from 'react';
import Home from './pages/Home';
import Result from './pages/Result';
import LoginRegisterModal from './components/LoginRegisterModal';

export default function App() {
  const [result, setResult] = useState(null);
  const [user, setUser] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900 dark:bg-gray-900 dark:text-gray-100 transition-colors">
      <header className="border-b border-gray-200 dark:border-gray-800">
        <nav className="container flex items-center justify-between py-3">
          <NavLink to="/" className="text-lg font-semibold">Image→Text Summarizer</NavLink>
          <div className="flex items-center gap-2">
            <NavLink to="/" className="btn btn-ghost">Home</NavLink>
            <NavLink to="/result" className="btn btn-ghost">Result</NavLink>
            {user ? (
              <span className="px-4 py-2 text-sm">Hello, {user.name}</span>
            ) : (
              <button className="btn btn-primary" onClick={() => setModalOpen(true)}>Login/Register</button>
            )}
          </div>
        </nav>
      </header>

      <main className="container py-6">
        <Routes>
          <Route path="/" element={<Home setResult={setResult} />} />
          <Route path="/result" element={<Result result={result} user={user} setModalOpen={setModalOpen} />} />
        </Routes>
      </main>

      <footer className="container py-10 text-center opacity-70">
        <p>© {new Date().getFullYear()} Multilingual Image‑to‑Text</p>
      </footer>

      {modalOpen && <LoginRegisterModal setUser={setUser} setModalOpen={setModalOpen} />}
    </div>
  );
}
