import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import ProductCard from '../components/ProductCard';
import Loader from '../components/Loader';
import { productAPI, categoryAPI } from '../services/api';

export default function Products() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filters, setFilters] = useState({
    search: searchParams.get('search') || '',
    category: searchParams.get('category') || '',
    gender: searchParams.get('gender') || '',
    minPrice: searchParams.get('min_price') || '',
    maxPrice: searchParams.get('max_price') || '',
  });

  useEffect(() => {
    // Synchronize filters when searchParams change (e.g. from navbar category selection)
    setFilters({
      search: searchParams.get('search') || '',
      category: searchParams.get('category') || '',
      gender: searchParams.get('gender') || '',
      minPrice: searchParams.get('min_price') || '',
      maxPrice: searchParams.get('max_price') || '',
    });
  }, [searchParams]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setIsLoading(true);
        const params = {};
        if (filters.search) params.search = filters.search;
        if (filters.category) params.category = filters.category;
        if (filters.gender) params.gender = filters.gender;
        if (filters.minPrice) params.min_price = filters.minPrice;
        if (filters.maxPrice) params.max_price = filters.maxPrice;

        const [prodRes, catRes] = await Promise.all([
          productAPI.getAllProducts(params),
          categoryAPI.getAllCategories(),
        ]);

        if (prodRes.data.success) setProducts(prodRes.data.data.products);
        if (catRes.data.success) setCategories(catRes.data.data);
      } catch (err) {
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchData();
  }, [filters]);

  const genderCategories = ['Clothing'];

  const handleFilterChange = (key, value) => {
    const newFilters = { ...filters, [key]: value };
    if (key === 'category') {
      const cat = categories.find(c => c.id === Number(value));
      if (!cat || !genderCategories.includes(cat.name)) {
        newFilters.gender = '';
      }
    }
    setFilters(newFilters);

    const newParams = {};
    Object.entries(newFilters).forEach(([k, v]) => {
      if (v) {
        if (k === 'minPrice') newParams['min_price'] = v;
        else if (k === 'maxPrice') newParams['max_price'] = v;
        else newParams[k] = v;
      }
    });
    setSearchParams(newParams);
  };

  const clearFilters = () => {
    setFilters({ search: '', category: '', gender: '', minPrice: '', maxPrice: '' });
    setSearchParams({});
  };

  return (
    <div className="min-h-screen bg-slate-50/50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Page Header */}
        <div className="mb-10">
          <span className="text-[10px] font-bold uppercase tracking-widest text-brand-600">Browse Catalog</span>
          <h1 className="text-3xl font-display font-extrabold text-slate-900 tracking-tight mt-1">Our Products</h1>
        </div>

        <div className="flex flex-col lg:flex-row gap-8">
          {/* Filters Sidebar */}
          <div className="lg:w-64 flex-shrink-0">
            <div className="bg-white rounded-2xl border border-slate-100 p-6 sticky top-24">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-base font-bold text-slate-900">Filters</h3>
                {Object.values(filters).some(v => v) && (
                  <button
                    onClick={clearFilters}
                    className="text-xs text-brand-600 hover:text-brand-700 font-bold"
                  >
                    Clear All
                  </button>
                )}
              </div>

              {/* Search */}
              <div className="mb-6">
                <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Search</label>
                <input
                  type="text"
                  value={filters.search}
                  onChange={(e) => handleFilterChange('search', e.target.value)}
                  placeholder="Type product details..."
                  className="w-full px-3.5 py-2 text-sm bg-slate-50 border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 focus:bg-white transition-all placeholder:text-slate-400"
                />
              </div>

              {/* Category */}
              <div className="mb-6">
                <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-3">Category</label>
                <div className="space-y-2.5">
                  <label className="flex items-center gap-2.5 cursor-pointer group">
                    <input
                      type="radio"
                      name="category"
                      checked={!filters.category}
                      onChange={() => handleFilterChange('category', '')}
                      className="w-4 h-4 text-brand-600 border-slate-300 focus:ring-brand-500"
                    />
                    <span className="text-sm text-slate-600 group-hover:text-brand-600 transition-colors">All Categories</span>
                  </label>
                  {categories.map((cat) => (
                    <label key={cat.id} className="flex items-center gap-2.5 cursor-pointer group">
                      <input
                        type="radio"
                        name="category"
                        checked={filters.category === String(cat.id)}
                        onChange={() => handleFilterChange('category', String(cat.id))}
                        className="w-4 h-4 text-brand-600 border-slate-300 focus:ring-brand-500"
                      />
                      <span className="text-sm text-slate-600 group-hover:text-brand-600 transition-colors">{cat.name}</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Gender Filter (Only shown for Clothing/Dresses categories) */}
              {(() => {
                const cat = categories.find(c => c.id === Number(filters.category));
                return cat && genderCategories.includes(cat.name);
              })() && (
                <div className="mb-6 border-t border-slate-100 pt-6">
                  <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-3">Gender</label>
                  <div className="space-y-2.5">
                    {['All', 'Men', 'Women'].map((g) => (
                      <label key={g} className="flex items-center gap-2.5 cursor-pointer group">
                        <input
                          type="radio"
                          name="gender"
                          checked={g === 'All' ? !filters.gender : filters.gender === g}
                          onChange={() => handleFilterChange('gender', g === 'All' ? '' : g)}
                          className="w-4 h-4 text-brand-600 border-slate-300 focus:ring-brand-500"
                        />
                        <span className="text-sm text-slate-600 group-hover:text-brand-600 transition-colors">{g}</span>
                      </label>
                    ))}
                  </div>
                </div>
              )}

              {/* Price Range */}
              <div className="border-t border-slate-100 pt-6">
                <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-3">Price Range</label>
                <div className="flex gap-2">
                  <input
                    type="number"
                    placeholder="Min"
                    value={filters.minPrice}
                    onChange={(e) => handleFilterChange('minPrice', e.target.value)}
                    className="w-1/2 px-3 py-2 text-xs bg-slate-50 border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20"
                  />
                  <input
                    type="number"
                    placeholder="Max"
                    value={filters.maxPrice}
                    onChange={(e) => handleFilterChange('maxPrice', e.target.value)}
                    className="w-1/2 px-3 py-2 text-xs bg-slate-50 border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-brand-500/20"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Products Grid */}
          <div className="flex-1">
            {isLoading ? (
              <Loader />
            ) : products.length === 0 ? (
              <div className="text-center py-20 bg-white border border-slate-100 rounded-3xl p-8">
                <div className="text-5xl mb-4">🔍</div>
                <h3 className="text-lg font-bold text-slate-900 mb-1">No products found</h3>
                <p className="text-sm text-slate-500 mb-6">Try adjusting your active filters or clear search query.</p>
                <button
                  onClick={clearFilters}
                  className="bg-slate-900 text-white text-xs font-bold px-5 py-2.5 rounded-xl hover:bg-brand-600 transition"
                >
                  Reset Filters
                </button>
              </div>
            ) : (
              <>
                <p className="text-xs text-slate-400 font-medium mb-6">Showing {products.length} product{products.length !== 1 ? 's' : ''}</p>
                <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-6">
                  {products.map((product) => (
                    <ProductCard key={product.id} product={product} />
                  ))}
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
