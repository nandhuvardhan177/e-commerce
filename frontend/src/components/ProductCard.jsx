import { Link } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';

export default function ProductCard({ product }) {
  const { addToCart } = useCart();
  const { addToWishlist, removeFromWishlist, isInWishlist } = useWishlist();
  
  const hasDiscount = product.discount_percent > 0;
  const finalPrice = hasDiscount 
    ? product.price * (1 - product.discount_percent / 100) 
    : product.price;

  const handleWishlistToggle = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (isInWishlist(product.id)) {
      removeFromWishlist(product.id);
    } else {
      addToWishlist(product.id);
    }
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-100 shadow-sm hover:shadow-md transition-all duration-350 overflow-hidden group flex flex-col h-full relative">
      {/* Product Image */}
      <Link to={`/products/${product.id}`} className="block relative overflow-hidden bg-slate-50 pt-[80%]">
        <img
          src={product.image_url}
          alt={product.name}
          className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
        />
        {hasDiscount && (
          <div className="absolute top-3 left-3 bg-rose-500 text-white text-[10px] font-extrabold px-2.5 py-1 rounded-full uppercase tracking-wider shadow-sm">
            {product.discount_percent}% OFF
          </div>
        )}
        {product.is_featured && (
          <div className="absolute top-3 left-3 bg-amber-500 text-white text-[10px] font-extrabold px-2.5 py-1 rounded-full uppercase tracking-wider shadow-sm">
            Featured
          </div>
        )}
        {product.stock_quantity > 0 && product.stock_quantity < 10 && (
          <div className="absolute top-3 right-12 bg-amber-500 text-white text-[10px] font-bold px-2.5 py-1 rounded-full uppercase tracking-wider shadow-sm">
            Only {product.stock_quantity} left
          </div>
        )}
        {product.stock_quantity === 0 && (
          <div className="absolute inset-0 bg-white/80 backdrop-blur-[2px] flex items-center justify-center">
            <span className="bg-slate-900 text-white text-xs font-bold px-3 py-1.5 rounded-lg uppercase tracking-wider">
              Out of Stock
            </span>
          </div>
        )}
      </Link>

      {/* Wishlist Button */}
      <button
        onClick={handleWishlistToggle}
        className="absolute top-3 right-3 bg-white/90 hover:bg-white p-2 rounded-full shadow-md transition-all z-10"
      >
        {isInWishlist(product.id) ? (
          <svg className="w-5 h-5 text-rose-500" fill="currentColor" viewBox="0 0 24 24">
            <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
          </svg>
        ) : (
          <svg className="w-5 h-5 text-slate-400 hover:text-rose-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
          </svg>
        )}
      </button>

      {/* Content */}
      <div className="p-5 flex-grow flex flex-col justify-between">
        <div>
          {/* Brand & Category */}
          <div className="flex items-center justify-between gap-2 mb-1.5">
            <span className="text-[11px] font-bold text-brand-600 uppercase tracking-widest">
              {product.brand || 'Brand'}
            </span>
            <span className="text-[11px] text-slate-400 font-medium">
              {product.category_name}
            </span>
          </div>
          
          {/* Product Title */}
          <Link to={`/products/${product.id}`} className="block mb-2">
            <h3 className="text-base font-bold text-slate-900 leading-snug hover:text-brand-600 transition-colors line-clamp-1">
              {product.name}
            </h3>
          </Link>

          {/* Ratings */}
          {product.rating > 0 && (
            <div className="flex items-center gap-1.5 mb-3.5">
              <div className="flex text-amber-400 text-xs">
                {'★'.repeat(Math.round(product.rating))}
                {'☆'.repeat(5 - Math.round(product.rating))}
              </div>
              <span className="text-xs text-slate-500 font-medium">
                {product.rating} ({product.reviews_count || 0})
              </span>
            </div>
          )}

          {/* Description */}
          <p className="text-slate-500 text-xs leading-relaxed mb-5 line-clamp-2">
            {product.description}
          </p>
        </div>

        {/* Pricing & Add to Cart */}
        <div className="flex items-center justify-between pt-4 border-t border-slate-50 mt-auto">
          <div className="flex flex-col">
            {hasDiscount && (
              <span className="text-xs text-slate-400 line-through font-medium">
                ${product.price.toFixed(2)}
              </span>
            )}
            <span className="text-lg font-extrabold text-slate-900 tracking-tight">
              ${finalPrice.toFixed(2)}
            </span>
          </div>
          
          <button
            onClick={() => addToCart(product)}
            disabled={product.stock_quantity === 0}
            className="bg-slate-900 hover:bg-brand-600 disabled:bg-slate-200 disabled:text-slate-400 text-white px-4 py-2.5 rounded-xl text-xs font-bold shadow-sm hover:shadow transition-all duration-200"
          >
            Add to Cart
          </button>
        </div>
      </div>
    </div>
  );
}
