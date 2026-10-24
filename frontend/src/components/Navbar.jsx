import React, { useState, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { BrainCircuit, LogOut, User } from 'lucide-react';

export default function Navbar() {
  const location = useLocation();
  const navigate = useNavigate();
  const [activeSection, setActiveSection] = useState('home');

  const isHomeActive = () => location.pathname === '/' && activeSection === 'home';
  const isHashActive = (hash) => location.pathname === '/' && activeSection === hash.replace('#', '');
  const isPathActive = (path) => location.pathname === path && path !== '/';

  const userName = localStorage.getItem('userName');
  const token = localStorage.getItem('token');
  const isLoggedIn = !!token;

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userName');
    navigate('/login');
  };

  const handleHomeClick = (e) => {
    if (location.pathname === '/') {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: 'smooth' });
      navigate('/', { replace: false });
      setActiveSection('home');
    }
  };

  const handleNavClick = (e, targetId) => {
    if (location.pathname === '/') {
      e.preventDefault();
      const el = document.getElementById(targetId);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth' });
        navigate(`/#${targetId}`, { replace: false });
        setActiveSection(targetId);
      }
    }
  };

  const [isScrolled, setIsScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 20);

      if (location.pathname === '/') {
        const sections = ['privacy', 'how-it-works'];
        let current = window.scrollY < 200 ? 'home' : '';
        
        for (const id of sections) {
          const el = document.getElementById(id);
          if (el) {
            const rect = el.getBoundingClientRect();
            if (rect.top <= 300 && rect.bottom >= 100) {
              current = id;
              break;
            }
          }
        }
        setActiveSection(current);
      } else {
        setActiveSection('');
      }
    };
    
    window.addEventListener('scroll', handleScroll);
    handleScroll(); // Initial check
    
    return () => window.removeEventListener('scroll', handleScroll);
  }, [location.pathname]);

  return (
    <div className={`fixed left-0 right-0 z-50 flex justify-center pointer-events-none transition-all duration-500 ${isScrolled ? 'top-4 px-4' : 'top-0 px-0'}`}>
      <nav className={`pointer-events-auto flex items-center justify-between transition-all duration-500 w-full ${
        isScrolled 
          ? 'max-w-5xl px-6 py-3 rounded-full bg-slate-900/80 backdrop-blur-xl border border-white/10 shadow-[0_8px_32px_rgba(0,0,0,0.4)]' 
          : 'max-w-7xl px-8 py-6 rounded-none bg-transparent border-transparent shadow-none'
      }`}>
        
        {/* Brand */}
        <Link 
          to="/" 
          onClick={handleHomeClick}
          className="flex items-center gap-2 text-xl font-bold text-white hover:text-blue-400 transition-colors font-display tracking-tight"
        >
          <BrainCircuit className="text-blue-500 w-6 h-6" />
          PsyNexus
        </Link>
        
        {/* Links */}
        <div className="hidden md:flex items-center gap-8">
          <Link 
            to="/" 
            onClick={handleHomeClick}
            className={`text-sm font-medium transition-colors ${isHomeActive() ? 'text-blue-400' : 'text-slate-300 hover:text-white'}`}
          >
            Home
          </Link>
          <Link 
            to="/#how-it-works" 
            onClick={(e) => handleNavClick(e, 'how-it-works')}
            className={`text-sm font-medium transition-colors ${isHashActive('#how-it-works') ? 'text-blue-400' : 'text-slate-300 hover:text-white'}`}
          >
            How It Works
          </Link>
          <Link 
            to={isLoggedIn ? "/assessment" : "/login"} 
            className={`text-sm font-medium transition-colors ${isPathActive('/assessment') ? 'text-blue-400' : 'text-slate-300 hover:text-white'}`}
          >
            Assessment
          </Link>
          <Link 
            to={isLoggedIn ? "/therapy" : "/login"} 
            className={`text-sm font-medium transition-colors ${isPathActive('/therapy') ? 'text-blue-400' : 'text-slate-300 hover:text-white'}`}
          >
            Nexi Therapist
          </Link>
          <Link 
            to="/#privacy" 
            onClick={(e) => handleNavClick(e, 'privacy')}
            className={`text-sm font-medium transition-colors ${isHashActive('#privacy') ? 'text-blue-400' : 'text-slate-300 hover:text-white'}`}
          >
            Privacy
          </Link>
        </div>
        
        {/* Auth / Profile */}
        <div className="flex items-center">
          {isLoggedIn ? (
            <div className="flex items-center gap-4">
              <Link to="/dashboard" className="text-sm font-medium text-slate-300 hover:text-white transition-colors hidden md:block mr-2">
                Dashboard
              </Link>
              <div className="flex items-center gap-2 text-sm font-medium text-emerald-400 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20">
                <User size={14} />
                {userName || 'User'}
              </div>
              <button 
                onClick={handleLogout}
                className="p-2 text-slate-400 hover:text-red-400 hover:bg-red-400/10 rounded-full transition-all"
                title="Logout"
              >
                <LogOut size={16} />
              </button>
            </div>
          ) : (
            <Link to="/login" className="px-6 py-2 rounded-full text-sm font-semibold bg-white/5 hover:bg-white/10 border border-white/10 hover:border-white/20 transition-all text-white shadow-sm">
              Sign In
            </Link>
          )}
        </div>
        
      </nav>
    </div>
  );
}
