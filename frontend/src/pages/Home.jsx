import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import ProductCard from '../components/ProductCard';
import Loader from '../components/Loader';
import { productAPI, categoryAPI } from '../services/api';

const CATEGORY_ICONS = {
  'Clothing': '👕', 'Home & Kitchen': '🏠', 'Garden': '🌱',
  'Jewelry': '💍', 'Mobiles': '📱', 'Laptops': '💻',
  'Watches': '⌚', 'Books': '📚', 'Beauty': '💄',
  'Shoes': '👟', 'Bags': '👜', 'Toys': '🧸'
};

const CATEGORY_BADGES = {
  'Mobiles': 'Hot', 'Laptops': 'New', 'Clothing': 'Trending',
  'Beauty': 'Popular', 'Toys': 'Fun'
};

export default function Home() {
  const [featuredProducts, setFeaturedProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [prodRes, catRes] = await Promise.all([
          productAPI.getAllProducts(),
          categoryAPI.getAllCategories()
        ]);
        if (prodRes.data.success) {
          setFeaturedProducts(prodRes.data.data.products);
        }
        if (catRes.data.success) {
          setCategories(catRes.data.data);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchData();
  }, []);

  return (
    <div className="min-h-screen bg-slate-50/50">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-slate-900 text-white py-24 lg:py-32">
        {/* Subtle dotted grid background */}
        <div className="absolute inset-0 bg-[radial-gradient(#334155_1px,transparent_1px)] bg-[size:28px_28px] opacity-25"></div>
        {/* Radial gradient overlay */}
        <div className="absolute inset-0 bg-gradient-to-b from-slate-900/0 via-slate-900/60 to-slate-900"></div>
        
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <span className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-bold bg-brand-500/15 text-brand-400 border border-brand-500/25 mb-7 uppercase tracking-wider">
            🏷️ Premium Experience
          </span>
          <h1 className="text-4xl sm:text-5xl lg:text-7xl font-display font-extrabold mb-6 tracking-tight leading-none text-white max-w-5xl mx-auto">
            Shop Smarter,<br />
            <span className="text-brand-400">Live Better</span>
          </h1>
          <p className="text-base sm:text-lg mb-12 text-slate-400 max-w-xl mx-auto leading-relaxed">
            Premium electronics, fashion staples, and home essentials from the world's most trusted brands.
          </p>
          <div className="flex flex-col sm:flex-row justify-center items-center gap-4">
            <Link
              to="/products"
              className="w-full sm:w-auto inline-flex justify-center items-center gap-2 bg-brand-600 hover:bg-brand-500 text-white px-8 py-4 rounded-xl text-sm font-bold shadow-lg shadow-brand-600/20 hover:shadow-brand-500/25 transition-all"
            >
              Explore Shop
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </Link>
            <Link
              to="/products?search=Clothing"
              className="w-full sm:w-auto inline-flex justify-center items-center gap-2 bg-white/10 hover:bg-white/15 border border-white/10 text-white px-8 py-4 rounded-xl text-sm font-bold backdrop-blur-sm transition-all"
            >
              👗 Clothing
            </Link>
          </div>

          {/* Stats row */}
          <div className="flex flex-wrap justify-center gap-10 mt-16 pt-12 border-t border-white/10">
            {[
              { val: '10,000+', label: 'Happy Customers' },
              { val: '500+', label: 'Premium Brands' },
              { val: '50,000+', label: 'Products' },
              { val: '4.8★', label: 'Average Rating' },
            ].map((stat) => (
              <div key={stat.label} className="text-center">
                <div className="text-2xl sm:text-3xl font-display font-extrabold text-white">{stat.val}</div>
                <div className="text-xs text-slate-400 font-semibold mt-1 uppercase tracking-wider">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Brands marquee strip */}
      <div className="bg-white border-b border-slate-100 py-5 overflow-hidden">
        <div className="flex gap-10 animate-marquee whitespace-nowrap">
          {['Apple', 'Sony', 'Dell', 'Nike', "Levi's", 'Adidas', 'Dyson', 'Nespresso', 'Apple', 'Sony', 'Dell', 'Nike', "Levi's", 'Adidas', 'Dyson', 'Nespresso'].map((brand, idx) => (
            <span key={idx} className="text-slate-300 font-display font-extrabold text-lg tracking-tight uppercase">
              {brand}
            </span>
          ))}
        </div>
      </div>

      {/* Categories */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-xl mx-auto mb-14">
            <span className="text-[10px] font-bold uppercase tracking-widest text-brand-600 mb-2 block">Browse by Department</span>
            <h2 className="text-2xl sm:text-3xl font-display font-bold text-slate-900 tracking-tight mb-3">
              Shop by Category
            </h2>
            <p className="text-sm text-slate-500 leading-relaxed">
              Browse our departments to find top-tier products tailored for your lifestyle.
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {categories.slice(0, 9).map((cat) => (
              <Link
                key={cat.id}
                to={`/products?category=${cat.id}`}
                className="group relative flex flex-col justify-between items-start bg-slate-50 hover:bg-white border border-slate-100 rounded-3xl p-8 hover:shadow-xl hover:border-slate-200/80 transition-all duration-300"
              >
                {CATEGORY_BADGES[cat.name] && (
                  <span className="absolute top-5 right-5 bg-brand-50 text-brand-700 text-[10px] font-bold px-2.5 py-0.5 rounded-full uppercase tracking-wider border border-brand-100">
                    {CATEGORY_BADGES[cat.name]}
                  </span>
                )}
                <div>
                  <div className="w-14 h-14 rounded-2xl bg-white border border-slate-100 flex items-center justify-center text-3xl shadow-sm mb-6 group-hover:scale-110 transition-transform">
                    {CATEGORY_ICONS[cat.name] || '📦'}
                  </div>
                  <h3 className="text-lg font-bold text-slate-900 mb-2 group-hover:text-brand-600 transition-colors">
                    {cat.name}
                  </h3>
                  <p className="text-xs text-slate-500 leading-relaxed mb-6">
                    Explore our {cat.name.toLowerCase()} collection featuring top brands and latest arrivals.
                  </p>
                </div>
                <span className="inline-flex items-center gap-1 text-xs font-bold text-brand-600 group-hover:text-brand-700">
                  Browse products
                  <svg className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M9 5l7 7-7 7" />
                  </svg>
                </span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Trust badges */}
      <section className="bg-brand-600 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {[
              { icon: '🚚', title: 'Free Shipping', desc: 'On orders over $50' },
              { icon: '↩️', title: 'Easy Returns', desc: '30-day return window' },
              { icon: '🔒', title: 'Secure Payment', desc: '256-bit SSL security' },
              { icon: '🎧', title: '24/7 Support', desc: 'Always here to help' },
            ].map((badge) => (
              <div key={badge.title} className="flex items-center gap-4">
                <div className="text-3xl">{badge.icon}</div>
                <div>
                  <div className="text-sm font-bold text-white">{badge.title}</div>
                  <div className="text-xs text-brand-200 font-medium">{badge.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Featured Products */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-end mb-12">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-widest text-brand-600">Curated Collection</span>
              <h2 className="text-2xl sm:text-3xl font-display font-bold text-slate-900 tracking-tight mt-1">Featured Deals</h2>
            </div>
            <Link
              to="/products"
              className="inline-flex items-center gap-1.5 text-xs font-bold text-brand-600 hover:text-brand-700 transition"
            >
              View all products
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M9 5l7 7-7 7" />
              </svg>
            </Link>
          </div>

          {isLoading ? (
            <Loader />
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
              {featuredProducts.slice(0, 4).map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Call to Action */}
      <section className="py-20 border-t border-slate-100 bg-white">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <span className="text-[10px] font-bold uppercase tracking-widest text-brand-600 mb-3 block">Limited Time</span>
          <h2 className="text-3xl sm:text-4xl font-display font-bold text-slate-900 tracking-tight mb-4">Elevate Your Everyday</h2>
          <p className="text-slate-500 text-sm max-w-lg mx-auto leading-relaxed mb-8">
            Special pricing, fast express delivery, and flexible installment plans available on thousands of top-brand products.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              to="/products"
              className="bg-slate-900 hover:bg-brand-600 text-white px-8 py-3.5 rounded-xl text-sm font-bold shadow-sm transition-all"
            >
              Start Shopping
            </Link>
            <Link
              to="/products?search=Mobiles"
              className="bg-slate-50 hover:bg-slate-100 text-slate-800 px-8 py-3.5 rounded-xl text-sm font-bold border border-slate-200 transition-all"
            >
              📱 New Mobiles
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
