import { Link, useNavigate } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';
import { categoryAPI } from '../services/api';

export default function Navbar() {
  const { cartCount, totalPrice } = useCart();
  const { wishlist } = useWishlist();
  const [searchTerm, setSearchTerm] = useState('');
  const [categories, setCategories] = useState([]);
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const [isScrolled, setIsScrolled] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const res = await categoryAPI.getAllCategories();
        if (res.data.success) setCategories(res.data.data);
      } catch (err) {
        console.error('Failed to load categories:', err);
      }
    };
    fetchCategories();

    const onScroll = () => setIsScrolled(window.scrollY > 10);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    navigate(searchTerm.trim() ? `/products?search=${encodeURIComponent(searchTerm.trim())}` : '/products');
  };

  return (
    <nav className={`bg-surface-900/95 backdrop-blur-md sticky top-0 z-40 transition-shadow ${isScrolled ? 'shadow-lg shadow-surface-950/20' : ''}`}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-18 py-3">

          {/* Logo */}
          <Link to="/" className="flex items-center gap-3 group flex-shrink-0">
            <div className="w-10 h-10 bg-brand-500 rounded-xl flex items-center justify-center text-white font-display font-extrabold text-xl shadow-lg shadow-brand-600/30 group-hover:bg-brand-400 transition-colors">
              E
            </div>
            <div className="hidden sm:block">
              <span className="text-xl font-display font-bold tracking-tight text-white group-hover:text-brand-400 transition-colors">
                E-Shop
              </span>
              <div className="text-[10px] text-surface-400 font-medium -mt-0.5 tracking-wider uppercase">Premium Store</div>
            </div>
          </Link>

          {/* Nav Links */}
          <div className="hidden md:flex items-center gap-7 ml-10">
            <Link to="/" className="text-surface-300 hover:text-white font-medium text-sm transition-colors">
              Home
            </Link>
            <Link to="/products" className="text-surface-300 hover:text-white font-medium text-sm transition-colors">
              Shop
            </Link>

            {/* Categories Dropdown */}
            <div
              className="relative"
              onMouseEnter={() => setIsDropdownOpen(true)}
              onMouseLeave={() => setIsDropdownOpen(false)}
            >
              <button className="flex items-center gap-1.5 text-surface-300 hover:text-white font-medium text-sm py-2 transition-colors focus:outline-none">
                Categories
                <svg className={`w-4 h-4 transition-transform duration-200 ${isDropdownOpen ? 'rotate-180 text-brand-400' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </button>

              {isDropdownOpen && (
                <div className="absolute left-0 top-full mt-1 w-56 bg-surface-800 border border-surface-700 rounded-2xl shadow-2xl shadow-surface-950/50 py-2 animate-fade-in z-50 overflow-hidden">
                  <Link
                    to="/products"
                    className="flex items-center gap-3 px-4 py-2.5 text-sm text-surface-300 hover:bg-surface-700 hover:text-brand-400 transition-colors"
                    onClick={() => setIsDropdownOpen(false)}
                  >
                    <span className="text-base">🏪</span>
                    All Categories
                  </Link>
                  <div className="h-px bg-surface-700 my-1 mx-3"></div>
                  {categories.map((cat) => (
                    <Link
                      key={cat.id}
                      to={`/products?category=${cat.id}`}
                      className="flex items-center gap-3 px-4 py-2.5 text-sm text-surface-300 hover:bg-surface-700 hover:text-brand-400 transition-colors"
                      onClick={() => setIsDropdownOpen(false)}
                    >
                       <span className="text-base">
                        {cat.name === 'Clothing' ? '👕' : cat.name === 'Home & Kitchen' ? '🏠' : cat.name === 'Garden' ? '🌱' : cat.name === 'Jewelry' ? '💍' : cat.name === 'Mobiles' ? '📱' : cat.name === 'Laptops' ? '💻' : cat.name === 'Watches' ? '⌚' : cat.name === 'Books' ? '📚' : cat.name === 'Beauty' ? '💄' : cat.name === 'Shoes' ? '👟' : cat.name === 'Bags' ? '👜' : cat.name === 'Toys' ? '🧸' : '📦'}
                      </span>
                      {cat.name}
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Search Bar */}
          <form onSubmit={handleSearch} className="flex-1 max-w-sm mx-6 hidden lg:flex">
            <div className="relative w-full">
              <input
                type="text"
                placeholder="Search products, brands..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-4 pr-10 py-2.5 text-sm bg-surface-800 border border-surface-700 rounded-full text-white placeholder:text-surface-500 focus:outline-none focus:ring-2 focus:ring-brand-500/40 focus:border-brand-500 transition-all"
              />
              <button type="submit" className="absolute right-3.5 top-1/2 -translate-y-1/2 text-surface-500 hover:text-brand-400 transition-colors">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </button>
            </div>
          </form>

          {/* Right Icons */}
          <div className="flex items-center gap-4">
            <Link to="/products" className="text-surface-400 hover:text-white text-sm font-medium transition sm:hidden">
              Shop
            </Link>

            {/* Wishlist Button */}
            <Link to="/wishlist" className="flex items-center gap-3 group">
              <div className="relative w-10 h-10 bg-surface-800 border border-surface-700 rounded-xl flex items-center justify-center group-hover:bg-rose-600 group-hover:border-rose-600 transition-all">
                <svg className="w-5 h-5 text-surface-300 group-hover:text-white transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                </svg>
                {wishlist.length > 0 && (
                  <span className="absolute -top-1.5 -right-1.5 bg-rose-500 text-white text-[10px] font-bold w-5 h-5 rounded-full flex items-center justify-center shadow-md">
                    {wishlist.length}
                  </span>
                )}
              </div>
              <div className="hidden sm:block text-left">
                <div className="text-[10px] text-surface-500 font-medium uppercase tracking-wider">Wishlist</div>
                <div className="text-sm font-bold text-white">{wishlist.length} items</div>
              </div>
            </Link>

            {/* Cart Button */}
            <Link to="/cart" className="flex items-center gap-3 group">
              <div className="relative w-10 h-10 bg-surface-800 border border-surface-700 rounded-xl flex items-center justify-center group-hover:bg-brand-600 group-hover:border-brand-600 transition-all">
                <svg className="w-5 h-5 text-surface-300 group-hover:text-white transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                </svg>
                {cartCount > 0 && (
                  <span className="absolute -top-1.5 -right-1.5 bg-accent-500 text-white text-[10px] font-bold w-5 h-5 rounded-full flex items-center justify-center shadow-md">
                    {cartCount}
                  </span>
                )}
              </div>
              <div className="hidden sm:block text-left">
                <div className="text-[10px] text-surface-500 font-medium uppercase tracking-wider">Cart</div>
                <div className="text-sm font-bold text-white">${totalPrice.toFixed(2)}</div>
              </div>
            </Link>
          </div>

        </div>
      </div>
    </nav>
  );
}
