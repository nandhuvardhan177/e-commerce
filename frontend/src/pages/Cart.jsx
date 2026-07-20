import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import Loader from '../components/Loader';

export default function Cart() {
  const navigate = useNavigate();
  const { cartItems, totalPrice, isLoading, updateQuantity, removeFromCart, clearCart } = useCart();

  const shipping = totalPrice > 50 || totalPrice === 0 ? 0 : 5.99;
  const tax = totalPrice * 0.08;
  const grandTotal = totalPrice + shipping + tax;

  // Calculate original list price and discount savings
  const totalOriginalPrice = cartItems.reduce(
    (sum, item) => sum + item.product.price * item.quantity,
    0
  );
  const discountSavings = totalOriginalPrice - totalPrice;

  return (
    <div className="min-h-screen bg-slate-50/50 pb-20">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="flex items-center gap-4 mb-8">
          <button
            onClick={() => navigate(-1)}
            className="flex items-center gap-2 text-slate-600 hover:text-brand-600 text-sm font-bold transition-colors"
          >
            ← Back
          </button>
          <h1 className="text-3xl font-display font-extrabold text-slate-900 tracking-tight">Shopping Cart</h1>
        </div>

        {isLoading ? (
          <Loader />
        ) : cartItems.length === 0 ? (
          <div className="text-center py-20 bg-white border border-slate-100 rounded-3xl shadow-sm max-w-2xl mx-auto p-8">
            <div className="w-16 h-16 rounded-full bg-slate-50 border border-slate-100 flex items-center justify-center text-3xl shadow-sm mb-6 mx-auto">
              🛒
            </div>
            <h2 className="text-xl font-bold text-slate-900 mb-2">Your cart is empty</h2>
            <p className="text-sm text-slate-500 mb-8 max-w-sm mx-auto">
              Looks like you haven't added anything to your cart yet. Let's find some premium products you'll love!
            </p>
            <Link
              to="/products"
              className="bg-slate-900 hover:bg-brand-600 text-white text-xs font-bold px-6 py-3 rounded-xl transition"
            >
              Start Shopping
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Cart Items List */}
            <div className="lg:col-span-2">
              <div className="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden">
                <div className="px-6 py-4 border-b border-slate-50 flex justify-between items-center bg-slate-50/20">
                  <h3 className="text-sm font-bold text-slate-800">Cart Items ({cartItems.length})</h3>
                  <button
                    onClick={() => clearCart()}
                    className="text-xs text-rose-500 font-bold hover:text-rose-600 transition"
                  >
                    Clear All
                  </button>
                </div>

                <div className="divide-y divide-slate-100">
                  {cartItems.map((item) => {
                    const hasDiscount = item.product.discount_percent > 0;
                    const finalUnitPrice = hasDiscount
                      ? item.product.price * (1 - item.product.discount_percent / 100)
                      : item.product.price;

                    return (
                      <div key={item.id} className="p-6 md:p-8 flex flex-col sm:flex-row gap-6">
                        <img
                          src={item.product.image_url}
                          alt={item.product.name}
                          className="w-full sm:w-28 h-32 object-cover rounded-xl border border-slate-100"
                        />
                        <div className="flex-1 flex flex-col md:flex-row justify-between items-start md:items-center">
                          <div className="flex-1 mb-4 md:mb-0">
                            {/* Brand */}
                            <span className="text-[10px] font-bold text-brand-600 uppercase tracking-widest block mb-1">
                              {item.product.brand || 'Brand'}
                            </span>
                            
                            {/* Title Link */}
                            <Link
                              to={`/products/${item.product.id}`}
                              className="text-base font-bold text-slate-900 hover:text-brand-600 transition"
                            >
                              {item.product.name}
                            </Link>

                            {/* Size selection badge */}
                            {item.selected_size && (
                              <div className="mt-1">
                                <span className="inline-block bg-slate-100 text-slate-800 text-[10px] font-bold px-2 py-0.5 rounded-md uppercase tracking-wider">
                                  Size: {item.selected_size}
                                </span>
                              </div>
                            )}

                            {/* Price labels */}
                            <div className="flex items-center gap-2 mt-2">
                              <span className="text-sm font-bold text-slate-800">
                                ${finalUnitPrice.toFixed(2)}
                              </span>
                              {hasDiscount && (
                                <span className="text-xs text-slate-400 line-through">
                                  ${item.product.price.toFixed(2)}
                                </span>
                              )}
                            </div>
                          </div>

                          <div className="flex flex-col items-end gap-3.5">
                            {/* Quantity Controls */}
                            <div className="flex items-center border border-slate-200 rounded-xl overflow-hidden bg-white">
                              <button
                                onClick={() => updateQuantity(item.id, item.quantity - 1)}
                                className="px-3.5 py-1.5 text-slate-500 hover:bg-slate-50 font-bold transition-colors"
                              >
                                -
                              </button>
                              <span className="px-4 py-1.5 font-bold text-slate-700 text-xs">{item.quantity}</span>
                              <button
                                onClick={() => updateQuantity(item.id, item.quantity + 1)}
                                className="px-3.5 py-1.5 text-slate-500 hover:bg-slate-50 font-bold transition-colors"
                              >
                                +
                              </button>
                            </div>
                            
                            <div className="flex items-center gap-3">
                              <span className="font-extrabold text-sm text-slate-900">
                                ${(finalUnitPrice * item.quantity).toFixed(2)}
                              </span>
                              <button
                                onClick={() => removeFromCart(item.id)}
                                className="p-1.5 text-rose-500 hover:bg-rose-50 rounded-lg transition"
                                title="Remove item"
                              >
                                🗑️
                              </button>
                            </div>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Pricing Summary Card */}
            <div className="lg:col-span-1">
              <div className="bg-white rounded-3xl border border-slate-100 p-8 shadow-sm sticky top-28">
                <h3 className="text-base font-bold text-slate-900 border-b border-slate-100 pb-4 mb-6 uppercase tracking-wider">
                  Order Summary
                </h3>

                <div className="space-y-4 mb-6 text-xs font-semibold leading-relaxed">
                  <div className="flex justify-between text-slate-500">
                    <span>Subtotal</span>
                    <span className="text-slate-800">${totalOriginalPrice.toFixed(2)}</span>
                  </div>
                  
                  {discountSavings > 0 && (
                    <div className="flex justify-between text-emerald-600">
                      <span>Discount Savings</span>
                      <span>-${discountSavings.toFixed(2)}</span>
                    </div>
                  )}

                  <div className="flex justify-between text-slate-500">
                    <span>Shipping</span>
                    <span className={shipping === 0 ? 'text-emerald-600 font-bold' : 'text-slate-800'}>
                      {shipping === 0 ? 'FREE' : `$${shipping.toFixed(2)}`}
                    </span>
                  </div>

                  <div className="flex justify-between text-slate-500">
                    <span>Estimated Tax (8%)</span>
                    <span className="text-slate-800">${tax.toFixed(2)}</span>
                  </div>
                </div>

                <div className="border-t border-slate-100 pt-4 mb-8">
                  <div className="flex justify-between text-base font-extrabold text-slate-900">
                    <span>Total Amount</span>
                    <span>${grandTotal.toFixed(2)}</span>
                  </div>
                </div>

                {shipping > 0 && (
                  <p className="text-[10px] text-slate-400 font-semibold text-center mb-6">
                    💡 Add ${(50 - totalPrice).toFixed(2)} more for FREE shipping!
                  </p>
                )}

                <button
                  onClick={() => alert('Proceeding to dummy payment checkout...')}
                  className="w-full bg-slate-900 hover:bg-brand-600 text-white py-3.5 rounded-xl text-xs font-bold shadow-sm hover:shadow transition-all"
                >
                  Proceed to Checkout
                </button>

                <Link
                  to="/products"
                  className="w-full block text-center text-xs font-bold text-slate-400 hover:text-brand-600 py-3.5 mt-2 transition"
                >
                  Continue Shopping
                </Link>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
