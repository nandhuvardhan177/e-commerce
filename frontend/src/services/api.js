import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Products API
export const productAPI = {
  getAllProducts: (params = {}) => apiClient.get('/products', { params }),
  getProductById: (id) => apiClient.get(`/products/${id}`),
  getFeaturedProducts: () => apiClient.get('/products/featured'),
  addProductReview: (id, data) => apiClient.post(`/products/${id}/reviews`, data),
};

// Categories API
export const categoryAPI = {
  getAllCategories: () => apiClient.get('/categories'),
};

// Cart API
export const cartAPI = {
  getCart: (userId = 1) => apiClient.get(`/cart/${userId}`),
  addToCart: (data) => apiClient.post('/cart', data),
  updateCartItem: (id, data) => apiClient.put(`/cart/${id}`, data),
  removeFromCart: (id) => apiClient.delete(`/cart/${id}`),
};

// Wishlist API
export const wishlistAPI = {
  getWishlist: (userId = 1) => apiClient.get(`/wishlist/${userId}`),
  addToWishlist: (userId = 1, productId) => apiClient.post(`/wishlist/${userId}/${productId}`),
  removeFromWishlist: (userId = 1, productId) => apiClient.delete(`/wishlist/${userId}/${productId}`),
};

export default apiClient;
