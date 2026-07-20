import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import ProductCard from '../components/ProductCard';
import { productAPI } from '../services/api';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';

export default function ProductDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [relatedProducts, setRelatedProducts] = useState([]);
  const [quantity, setQuantity] = useState(1);
  const [activeImage, setActiveImage] = useState('');
  const [selectedSize, setSelectedSize] = useState('');
  
  // EMI state
  const [emiTenure, setEmiTenure] = useState(12);

  // Delivery Zip Code state
  const [zipCode, setZipCode] = useState(() => localStorage.getItem('user_zipcode') || '');
  const [deliveryEstimation, setDeliveryEstimation] = useState(null);
  const [zipError, setZipError] = useState('');

  // Review Form state
  const [reviewForm, setReviewForm] = useState({ username: '', rating: 5, comment: '' });
  const [reviewError, setReviewError] = useState('');
  const [reviewSuccess, setReviewSuccess] = useState('');

  const { addToCart } = useCart();
  const { wishlist, toggleWishlist } = useWishlist();
  const isInWishlist = wishlist.some(item => item.id === Number(id));

  useEffect(() => {
    const fetchProduct = async () => {
      try {
        setIsLoading(true);
        const [prodRes, allProdRes] = await Promise.all([
          productAPI.getProductById(id),
          productAPI.getAllProducts(),
        ]);
        
        if (prodRes.data.success) {
          const prod = prodRes.data.data;
          setProduct(prod);
          setActiveImage(prod.image_url);
          // Preselect size if not set and sizes exist
          if (prod.sizes && prod.sizes.length > 0) {
            setSelectedSize('');
          }
        }
        
        if (allProdRes.data.success) {
          setRelatedProducts(
            allProdRes.data.data.products.filter((p) => p.id !== Number(id)).slice(0, 4)
          );
        }
      } catch (err) {
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchProduct();
  }, [id]);

  if (isLoading) return <Loader />;
  if (!product)
    return (
      <div className="min-h-[60vh] flex items-center justify-center">
        <div className="text-center">
          <p className="text-slate-500 mb-4">Product not found</p>
          <Link
            to="/products"
            className="text-brand-600 font-bold hover:text-brand-700">
            Back to Products
          </Link>
        </div>
      </div>
    );

  const hasDiscount = product.discount_percent > 0;
  const finalPrice = hasDiscount 
    ? product.price * (1 - product.discount_percent / 100) 
    : product.price;
  const savings = product.price - finalPrice;

  // Calculate EMI Monthly Installments
  const calculateEMI = (months) => {
    let interestRate = 0;
    if (months === 6) interestRate = 0.05; // 5% total interest
    if (months === 12) interestRate = 0.10; // 10% total interest
    
    const totalAmount = finalPrice * (1 + interestRate);
    return (totalAmount / months).toFixed(2);
  };

  // Check Zip Code for Delivery dates
  const handleZipCheck = (e) => {
    e.preventDefault();
    if (!zipCode.trim() || !/^\d{5,6}$/.test(zipCode.trim())) {
      setZipError('Please enter a valid 5 or 6 digit Zip/PIN Code.');
      setDeliveryEstimation(null);
      return;
    }
    setZipError('');
    localStorage.setItem('user_zipcode', zipCode.trim());

    // Generate simulated shipping dates based on zip code values
    const today = new Date();
    const formatDate = (days) => {
      const targetDate = new Date(today);
      targetDate.setDate(today.getDate() + days);
      return targetDate.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
    };

    const isSameDayEligible = zipCode.endsWith('0') || zipCode.endsWith('5') || finalPrice >= 500;
    
    setDeliveryEstimation({
      sameDay: isSameDayEligible ? 'Today, by 9 PM' : null,
      express: formatDate(1) + ' - ' + formatDate(2),
      standard: formatDate(3) + ' - ' + formatDate(5),
    });
  };

  // Submit Review Form
  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    setReviewError('');
    setReviewSuccess('');

    if (!reviewForm.username.trim()) {
      setReviewError('Please enter your name.');
      return;
    }
    if (!reviewForm.comment.trim()) {
      setReviewError('Please enter review comments.');
      return;
    }

    try {
      const res = await productAPI.addProductReview(product.id, {
        username: reviewForm.username.trim(),
        rating: reviewForm.rating,
        comment: reviewForm.comment.trim(),
      });

      if (res.data.success) {
        setReviewSuccess('Thank you! Your review was successfully submitted.');
        
        // Add new review to active list locally to avoid full page reload
        const addedReview = res.data.data;
        const updatedReviews = [addedReview, ...product.reviews];
        
        // Recompute average rating
        const totalRating = updatedReviews.reduce((sum, r) => sum + r.rating, 0);
        const avgRating = Number((totalRating / updatedReviews.length).toFixed(1));

        setProduct({
          ...product,
          reviews: updatedReviews,
          reviews_count: updatedReviews.length,
          rating: avgRating,
        });

        // Reset review form inputs
        setReviewForm({ username: '', rating: 5, comment: '' });
      }
    } catch (err) {
      console.error(err);
      setReviewError('Failed to submit review. Please try again.');
    }
  };

  // Handle Add to Cart with sizes validation
  const handleAddToCart = () => {
    if (product.sizes && product.sizes.length > 0 && !selectedSize) {
      alert('Please select a size before adding to cart.');
      return;
    }
    addToCart(product, quantity, selectedSize || null);
  };

  // Reviews distribution bars helper
  const starDistribution = [5, 4, 3, 2, 1].map((stars) => {
    const count = product.reviews.filter((r) => r.rating === stars).length;
    const percentage = product.reviews.length > 0 ? (count / product.reviews.length) * 100 : 0;
    return { stars, count, percentage };
  });

  return (
    <div className="min-h-screen bg-slate-50/50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Back Button & Breadcrumb */}
        <div className="flex items-center gap-4 mb-8">
          <button 
            onClick={() => navigate(-1)} 
            className="flex items-center gap-2 text-slate-600 hover:text-brand-600 text-sm font-bold transition-colors"
          >
            ← Back
          </button>
          <nav className="text-xs font-semibold text-slate-400 flex items-center gap-2">
            <Link to="/" className="hover:text-brand-600 transition-colors">Home</Link>
            <span>/</span>
            <Link to="/products" className="hover:text-brand-600 transition-colors">Products</Link>
            <span>/</span>
            <span className="text-slate-600 font-bold truncate max-w-[200px]">{product.name}</span>
          </nav>
        </div>

        {/* Main Details Card */}
        <div className="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden mb-12">
          <div className="grid grid-cols-1 lg:grid-cols-2">
            {/* Gallery Column */}
            <div className="p-6 sm:p-8 flex flex-col gap-4 border-r border-slate-100">
              <div className="relative overflow-hidden bg-slate-50 rounded-2xl pt-[85%] border border-slate-100">
                <img
                  src={activeImage}
                  alt={product.name}
                  className="absolute inset-0 w-full h-full object-cover transition-transform duration-300 hover:scale-105"
                />
              </div>

              {/* Thumbnails Row */}
              {product.images && product.images.length > 1 && (
                <div className="flex gap-3 overflow-x-auto py-1">
                  {product.images.map((img, idx) => (
                    <button
                      key={idx}
                      onClick={() => setActiveImage(img)}
                      className={`relative w-20 h-20 rounded-xl overflow-hidden bg-slate-50 flex-shrink-0 border-2 transition-all ${
                        activeImage === img ? 'border-brand-600 shadow-sm' : 'border-slate-100 hover:border-slate-200'
                      }`}
                    >
                      <img src={img} alt={`${product.name} thumb ${idx}`} className="w-full h-full object-cover" />
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Product Meta Column */}
            <div className="p-8 lg:p-10 flex flex-col justify-between">
              <div>
                {/* Brand & Categories */}
                <div className="flex items-center gap-3 mb-3">
                  <span className="bg-brand-50 text-brand-700 text-[10px] font-extrabold px-3 py-1 rounded-full uppercase tracking-wider">
                    {product.brand || 'Brand'}
                  </span>
                  <span className="text-xs text-slate-400 font-medium">{product.category_name}</span>
                  {product.gender && (
                    <span className="bg-slate-100 text-slate-700 text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                      {product.gender}
                    </span>
                  )}
                </div>

                {/* Name */}
                <h1 className="text-3xl font-display font-bold text-slate-900 tracking-tight leading-snug mb-3">
                  {product.name}
                </h1>

                {/* Rating Badge */}
                {product.rating > 0 && (
                  <div className="flex items-center gap-2 mb-6">
                    <div className="flex text-amber-400 text-sm">
                      {'★'.repeat(Math.round(product.rating))}
                      {'☆'.repeat(5 - Math.round(product.rating))}
                    </div>
                    <span className="text-xs font-bold text-slate-800">{product.rating}</span>
                    <span className="text-xs text-slate-400 font-medium">({product.reviews_count} reviews)</span>
                  </div>
                )}

                {/* Price and discount section */}
                <div className="mb-6 flex items-baseline gap-3">
                  <span className="text-3xl font-display font-extrabold text-slate-900">
                    ${finalPrice.toFixed(2)}
                  </span>
                  {hasDiscount && (
                    <>
                      <span className="text-slate-400 line-through text-lg font-medium">${product.price.toFixed(2)}</span>
                      <span className="bg-rose-50 text-rose-600 text-xs font-bold px-2.5 py-0.5 rounded-md">
                        Save ${savings.toFixed(2)} ({product.discount_percent}% OFF)
                      </span>
                    </>
                  )}
                </div>

                {/* Description */}
                <p className="text-slate-500 text-sm leading-relaxed mb-6 border-b border-slate-100 pb-6">
                  {product.description}
                </p>

                {/* Sizes selection (if available) */}
                {product.sizes && product.sizes.length > 0 && (
                  <div className="mb-6 border-b border-slate-100 pb-6">
                    <div className="flex justify-between items-center mb-3">
                      <span className="text-xs font-bold text-slate-800 uppercase tracking-wider">Select Size</span>
                      <span className="text-xs text-brand-600 font-semibold cursor-pointer hover:underline">Size Chart</span>
                    </div>
                    <div className="flex flex-wrap gap-2.5">
                      {product.sizes.map((sz) => (
                        <button
                          key={sz}
                          onClick={() => setSelectedSize(sz)}
                          className={`w-12 h-12 rounded-xl text-xs font-bold border-2 transition-all flex items-center justify-center ${
                            selectedSize === sz
                              ? 'bg-slate-900 border-slate-900 text-white shadow-sm'
                              : 'bg-white border-slate-200 text-slate-700 hover:border-slate-300'
                          }`}
                        >
                          {sz}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Quantity & Stock Status */}
                <div className="flex items-center gap-8 mb-8">
                  <div>
                    <span className="block text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-2">Quantity</span>
                    <div className="flex items-center border border-slate-200 rounded-xl overflow-hidden w-32 bg-white">
                      <button
                        onClick={() => setQuantity(Math.max(1, quantity - 1))}
                        disabled={product.stock_quantity === 0}
                        className="px-3.5 py-2.5 text-slate-500 hover:bg-slate-50 font-bold transition-colors disabled:opacity-30"
                      >
                        -
                      </button>
                      <span className="flex-1 text-center font-bold text-slate-800 text-sm">{quantity}</span>
                      <button
                        onClick={() => setQuantity(Math.min(quantity + 1, product.stock_quantity))}
                        disabled={product.stock_quantity === 0}
                        className="px-3.5 py-2.5 text-slate-500 hover:bg-slate-50 font-bold transition-colors disabled:opacity-30"
                      >
                        +
                      </button>
                    </div>
                  </div>

                  <div className="flex-grow pt-4">
                    {product.stock_quantity > 0 ? (
                      <span className="text-xs text-emerald-600 font-bold flex items-center gap-1.5">
                        <span className="w-2.5 h-2.5 bg-emerald-500 rounded-full animate-ping"></span>
                        In Stock ({product.stock_quantity} units left)
                      </span>
                    ) : (
                      <span className="text-xs text-rose-500 font-bold flex items-center gap-1.5">
                        <span className="w-2.5 h-2.5 bg-rose-500 rounded-full"></span>
                        Temporarily Out of Stock
                      </span>
                    )}
                  </div>
                </div>
              </div>

              {/* Add to Cart Actions */}
              <div className="flex gap-3">
                <button
                  onClick={handleAddToCart}
                  disabled={product.stock_quantity === 0}
                  className="flex-1 bg-slate-900 hover:bg-brand-600 text-white py-4 rounded-2xl font-bold text-sm shadow-md hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Add to Cart — ${(finalPrice * quantity).toFixed(2)}
                </button>
                <button
                  onClick={() => toggleWishlist(product)}
                  title={isInWishlist ? "Remove from Wishlist" : "Add to Wishlist"}
                  className={`w-14 h-14 flex items-center justify-center border-2 rounded-2xl text-xl transition-all ${
                    isInWishlist
                      ? 'border-rose-400 bg-rose-50 text-rose-600'
                      : 'border-slate-200 hover:border-rose-300 hover:bg-rose-50'
                  }`}
                >
                  {isInWishlist ? '♥' : '♡'}
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Lower Info Grid: Features, Delivery, and EMI Calculator */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
          {/* Specifications Card */}
          {product.specifications && (
            <div className="bg-white rounded-3xl border border-slate-100 p-6 sm:p-8 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 border-b border-slate-100 pb-4 mb-5 uppercase tracking-wider">
                Specifications
              </h3>
              <div className="divide-y divide-slate-100 border border-slate-100 rounded-2xl overflow-hidden bg-slate-50/50">
                {Object.entries(product.specifications).map(([key, val]) => (
                  <div key={key} className="grid grid-cols-3 p-4 text-xs font-semibold leading-relaxed">
                    <span className="text-slate-400 capitalize">{key}</span>
                    <span className="text-slate-700 col-span-2">{val}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="space-y-8">
            {/* Delivery Checker */}
            <div className="bg-white rounded-3xl border border-slate-100 p-6 sm:p-8 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 border-b border-slate-100 pb-4 mb-4 uppercase tracking-wider">
                Delivery Options
              </h3>
              <form onSubmit={handleZipCheck} className="flex gap-2 mb-4">
                <input
                  type="text"
                  placeholder="Enter Pin/Zip Code"
                  value={zipCode}
                  onChange={(e) => setZipCode(e.target.value)}
                  className="flex-1 px-4 py-3 text-sm bg-slate-50 border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
                />
                <button
                  type="submit"
                  className="bg-slate-900 hover:bg-brand-600 text-white text-xs font-bold px-5 py-3 rounded-xl transition"
                >
                  Check
                </button>
              </form>

              {zipError && <p className="text-xs text-rose-500 font-bold mb-3">{zipError}</p>}

              {deliveryEstimation ? (
                <div className="space-y-4">
                  {deliveryEstimation.sameDay && (
                    <div className="flex items-center gap-3 p-3.5 bg-emerald-50/60 rounded-xl border border-emerald-100/50 text-xs">
                      <span className="text-2xl">⚡</span>
                      <div>
                        <span className="font-bold text-emerald-800 block">Same Day Delivery</span>
                        <span className="text-slate-500 font-semibold">{deliveryEstimation.sameDay}</span>
                      </div>
                    </div>
                  )}
                  <div className="flex items-center gap-3 p-3.5 bg-slate-50 rounded-xl border border-slate-100/80 text-xs">
                    <span className="text-2xl">🚀</span>
                    <div>
                      <span className="font-bold text-slate-800 block">Express Shipping ($9.99)</span>
                      <span className="text-slate-500 font-semibold">Delivered in {deliveryEstimation.express}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 p-3.5 bg-slate-50 rounded-xl border border-slate-100/80 text-xs">
                    <span className="text-2xl">📦</span>
                    <div>
                      <span className="font-bold text-slate-800 block">Standard Shipping (FREE)</span>
                      <span className="text-slate-500 font-semibold">Delivered in {deliveryEstimation.standard}</span>
                    </div>
                  </div>
                </div>
              ) : (
                <p className="text-xs text-slate-400 leading-relaxed font-semibold">
                  Provide your ZIP code to calculate standard, express, and same-day delivery availability.
                </p>
              )}
            </div>

            {/* EMI Options (For prices >= 300) */}
            {finalPrice >= 300 && (
              <div className="bg-white rounded-3xl border border-slate-100 p-6 sm:p-8 shadow-sm">
                <h3 className="text-base font-bold text-slate-900 border-b border-slate-100 pb-4 mb-4 uppercase tracking-wider flex items-center gap-2">
                  🏦 EMI Installments & Plans
                </h3>
                <p className="text-xs text-slate-500 leading-relaxed mb-6 font-semibold">
                  Select a monthly installment plan that fits your budget. Pay in monthly structures.
                </p>

                <div className="space-y-3 mb-6">
                  {[
                    { tenure: 3, label: '3 Months (No Cost EMI)', interest: '0% Interest' },
                    { tenure: 6, label: '6 Months Plan', interest: '5% Interest' },
                    { tenure: 12, label: '12 Months Plan', interest: '10% Interest' },
                  ].map((plan) => (
                    <label
                      key={plan.tenure}
                      className={`flex justify-between items-center p-3.5 border-2 rounded-xl cursor-pointer transition-all ${
                        emiTenure === plan.tenure
                          ? 'border-brand-600 bg-brand-50/10'
                          : 'border-slate-100 hover:border-slate-200'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <input
                          type="radio"
                          name="emi_plan"
                          checked={emiTenure === plan.tenure}
                          onChange={() => setEmiTenure(plan.tenure)}
                          className="w-4 h-4 text-brand-600 focus:ring-brand-500"
                        />
                        <div className="text-xs">
                          <span className="font-bold text-slate-800 block">{plan.label}</span>
                          <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">{plan.interest}</span>
                        </div>
                      </div>
                      <span className="text-sm font-extrabold text-slate-900">
                        ${calculateEMI(plan.tenure)}/mo
                      </span>
                    </label>
                  ))}
                </div>

                <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100 text-[11px] text-slate-500 leading-relaxed font-semibold">
                  💡 You will be billed <span className="font-bold text-slate-800">${calculateEMI(emiTenure)}/month</span> for{' '}
                  <span className="font-bold text-slate-800">{emiTenure} months</span>. Payment terms are verified at checkout.
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Ratings and Reviews Section */}
        <section className="bg-white rounded-3xl border border-slate-100 p-8 shadow-sm mb-12">
          <h2 className="text-2xl font-display font-bold text-slate-900 tracking-tight mb-8">
            Ratings & Customer Reviews
          </h2>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-10">
            {/* Left: Overall Ratings Score */}
            <div className="flex flex-col items-center justify-center p-6 border-r border-slate-100 text-center">
              <span className="text-6xl font-display font-extrabold text-slate-900 mb-2">
                {product.rating > 0 ? product.rating : '0.0'}
              </span>
              <div className="flex text-amber-400 text-lg mb-2">
                {'★'.repeat(Math.round(product.rating))}
                {'☆'.repeat(5 - Math.round(product.rating))}
              </div>
              <span className="text-xs text-slate-400 font-bold uppercase tracking-wider">
                {product.reviews_count} Customer Reviews
              </span>
            </div>

            {/* Middle: Rating Distribution Bars */}
            <div className="space-y-3.5 flex flex-col justify-center">
              {starDistribution.map((row) => (
                <div key={row.stars} className="flex items-center gap-3 text-xs font-semibold">
                  <span className="w-12 text-slate-500">{row.stars} Stars</span>
                  <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-brand-500 rounded-full"
                      style={{ width: `${row.percentage}%` }}
                    ></div>
                  </div>
                  <span className="w-8 text-right text-slate-400">{row.count}</span>
                </div>
              ))}
            </div>

            {/* Right: Write a Review Form */}
            <div className="bg-slate-50/50 border border-slate-100 p-6 rounded-2xl">
              <h4 className="text-sm font-bold text-slate-800 mb-4 uppercase tracking-wider">Write a Review</h4>
              <form onSubmit={handleReviewSubmit} className="space-y-4">
                <div>
                  <input
                    type="text"
                    placeholder="Your Name"
                    value={reviewForm.username}
                    onChange={(e) => setReviewForm({ ...reviewForm, username: e.target.value })}
                    className="w-full px-3.5 py-2 text-xs bg-white border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20"
                  />
                </div>

                <div>
                  <label className="block text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-2">Rating</label>
                  <select
                    value={reviewForm.rating}
                    onChange={(e) => setReviewForm({ ...reviewForm, rating: Number(e.target.value) })}
                    className="w-full px-3 py-2 text-xs bg-white border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20 font-bold"
                  >
                    <option value={5}>★★★★★ (5 Stars)</option>
                    <option value={4}>★★★★☆ (4 Stars)</option>
                    <option value={3}>★★★☆☆ (3 Stars)</option>
                    <option value={2}>★★☆☆☆ (2 Stars)</option>
                    <option value={1}>★☆☆☆☆ (1 Stars)</option>
                  </select>
                </div>

                <div>
                  <textarea
                    rows={3}
                    placeholder="Describe your experience with the product..."
                    value={reviewForm.comment}
                    onChange={(e) => setReviewForm({ ...reviewForm, comment: e.target.value })}
                    className="w-full px-3.5 py-2.5 text-xs bg-white border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20"
                  ></textarea>
                </div>

                {reviewError && <p className="text-xs text-rose-500 font-bold">{reviewError}</p>}
                {reviewSuccess && <p className="text-xs text-emerald-600 font-bold">{reviewSuccess}</p>}

                <button
                  type="submit"
                  className="w-full bg-slate-900 hover:bg-brand-600 text-white text-xs font-bold py-2.5 rounded-xl transition-all"
                >
                  Submit Review
                </button>
              </form>
            </div>
          </div>

          {/* Individual Reviews List */}
          <div className="mt-12 pt-8 border-t border-slate-100 space-y-6">
            <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-6">Customer Testimonials</h4>
            {product.reviews && product.reviews.length > 0 ? (
              <div className="space-y-6">
                {product.reviews.map((rev) => (
                  <div key={rev.id} className="bg-slate-50/30 p-5 rounded-2xl border border-slate-100 flex gap-4">
                    {/* User initials circle */}
                    <div className="w-10 h-10 rounded-full bg-brand-50 border border-brand-100 text-brand-700 font-bold flex items-center justify-center flex-shrink-0 text-sm">
                      {rev.username.slice(0, 2).toUpperCase()}
                    </div>
                    <div className="flex-grow">
                      <div className="flex justify-between items-baseline mb-2">
                        <span className="text-xs font-bold text-slate-800">{rev.username}</span>
                        <span className="text-[10px] text-slate-400 font-medium">{rev.created_at}</span>
                      </div>
                      <div className="flex text-amber-400 text-xs mb-3">
                        {'★'.repeat(rev.rating)}
                        {'☆'.repeat(5 - rev.rating)}
                      </div>
                      <p className="text-slate-500 text-xs leading-relaxed font-semibold">
                        {rev.comment}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-slate-400 font-semibold italic text-center py-6">No reviews left for this product. Be the first to review!</p>
            )}
          </div>
        </section>

        {/* Related Products */}
        {relatedProducts.length > 0 && (
          <section className="mt-16">
            <div className="mb-10 text-center sm:text-left">
              <span className="text-[10px] font-bold uppercase tracking-widest text-brand-600">Cross-Shop Deals</span>
              <h2 className="text-2xl font-display font-bold text-slate-900 tracking-tight mt-1">Customers Also Viewed</h2>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
              {relatedProducts.map((p) => (
                <ProductCard key={p.id} product={p} />
              ))}
            </div>
          </section>
        )}
      </div>
    </div>
  );
}
