import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="bg-slate-900 text-white">
      {/* Trust Badges Bar */}
      <div className="border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {[
              { icon: '🚚', title: 'Free Delivery', desc: 'On orders over $50' },
              { icon: '🔒', title: 'Secure Payments', desc: '256-bit SSL encryption' },
              { icon: '↩️', title: 'Easy Returns', desc: '30-day free returns policy' },
              { icon: '🎧', title: '24/7 Support', desc: 'Dedicated customer care' },
            ].map((item) => (
              <div key={item.title} className="flex items-center gap-3">
                <span className="text-2xl">{item.icon}</span>
                <div>
                  <div className="text-xs font-bold text-white">{item.title}</div>
                  <div className="text-[11px] text-slate-400 font-medium">{item.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Main Footer Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-10">
          {/* Brand */}
          <div className="md:col-span-1">
            <Link to="/" className="flex items-center gap-2.5 mb-4">
              <div className="w-9 h-9 bg-brand-600 rounded-xl flex items-center justify-center text-white font-extrabold text-lg">
                E
              </div>
              <span className="text-lg font-bold tracking-tight text-white">E-Shop</span>
            </Link>
            <p className="text-sm text-slate-400 leading-relaxed mb-5">
              Curated premium products from the world's best brands, delivered to your door with care and speed.
            </p>
            <div className="flex gap-3">
              {['𝕏', 'f', 'in'].map((icon) => (
                <button key={icon} className="w-9 h-9 rounded-xl bg-slate-800 hover:bg-slate-700 flex items-center justify-center text-slate-400 hover:text-white transition-all text-sm font-bold">
                  {icon}
                </button>
              ))}
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-widest text-slate-400 mb-5">Shop</h4>
            <ul className="space-y-3">
              {[
                { label: 'All Products', to: '/products' },
                { label: 'Mobiles', to: '/products?search=Mobiles' },
                { label: 'Laptops', to: '/products?search=Laptops' },
                { label: 'Clothing', to: '/products?search=Clothing' },
              ].map((link) => (
                <li key={link.label}>
                  <Link to={link.to} className="text-sm text-slate-400 hover:text-white transition-colors font-medium">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Customer Service */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-widest text-slate-400 mb-5">Help</h4>
            <ul className="space-y-3">
              {['Help Center', 'Shipping Info', 'Returns & Refunds', 'Contact Us', 'Track Order'].map((item) => (
                <li key={item}>
                  <span className="text-sm text-slate-400 hover:text-white transition-colors font-medium cursor-pointer">{item}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Newsletter */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-widest text-slate-400 mb-5">Stay Updated</h4>
            <p className="text-sm text-slate-400 leading-relaxed mb-4">
              Subscribe for exclusive deals and early access to new arrivals.
            </p>
            <div className="flex gap-2">
              <input
                type="email"
                placeholder="your@email.com"
                className="flex-1 px-3.5 py-2.5 text-xs bg-slate-800 border border-slate-700 rounded-xl text-white placeholder:text-slate-500 focus:outline-none focus:ring-1 focus:ring-brand-500 focus:border-brand-500 transition"
              />
              <button className="px-4 py-2.5 bg-brand-600 hover:bg-brand-700 text-white text-xs font-bold rounded-xl transition whitespace-nowrap">
                Join
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Bar */}
      <div className="border-t border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 flex flex-col sm:flex-row justify-between items-center gap-3">
          <p className="text-xs text-slate-500 font-medium">
            &copy; {new Date().getFullYear()} E-Shop. All rights reserved.
          </p>
          <div className="flex items-center gap-4">
            {['Privacy Policy', 'Terms of Service', 'Cookie Policy'].map((item) => (
              <span key={item} className="text-xs text-slate-500 hover:text-slate-300 cursor-pointer transition font-medium">
                {item}
              </span>
            ))}
          </div>
        </div>
      </div>
    </footer>
  );
}
