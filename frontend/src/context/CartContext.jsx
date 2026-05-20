import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { io } from 'socket.io-client';
import axios from 'axios';

const CartContext = createContext(null);
const SOCKET_URL = 'http://localhost:4000';
const API_BASE_URL = 'http://localhost:5000/api';
const DEFAULT_USER_ID = 1;

export function CartProvider({ children }) {
  const [cartItems, setCartItems] = useState([]);
  const [cartCount, setCartCount] = useState(0);
  const [totalPrice, setTotalPrice] = useState(0);
  const [socket, setSocket] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    const newSocket = io(SOCKET_URL);
    newSocket.on('connect', () => {
      newSocket.emit('join_user_room', DEFAULT_USER_ID);
    });
    newSocket.on('cart_updated', (data) => {
      if (data.cartTotal !== undefined) setTotalPrice(data.cartTotal);
      if (data.cartCount !== undefined) setCartCount(data.cartCount);
      fetchCart();
    });
    setSocket(newSocket);
    return () => newSocket.disconnect();
  }, []);

  const fetchCart = useCallback(async () => {
    setIsLoading(true);
    try {
      const res = await axios.get(`${API_BASE_URL}/cart/${DEFAULT_USER_ID}`);
      setCartItems(res.data.data.items);
      setTotalPrice(res.data.data.total);
      setCartCount(res.data.data.count);
    } catch (err) {
      console.error('Failed to fetch cart:', err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => { fetchCart(); }, [fetchCart]);

  const addToCart = async (product, quantity = 1) => {
    try {
      await axios.post(`${API_BASE_URL}/cart`, {
        user_id: DEFAULT_USER_ID,
        product_id: product.id,
        quantity
      });
      fetchCart();
      if (socket) {
        socket.emit('add_to_cart', {
          userId: DEFAULT_USER_ID,
          productName: product.name,
          productId: product.id
        });
      }
      return { success: true };
    } catch (err) {
      return { success: false, error: err.message };
    }
  };

  const updateQuantity = async (cartId, quantity) => {
    try {
      await axios.put(`${API_BASE_URL}/cart/${cartId}`, { quantity });
      fetchCart();
      return { success: true };
    } catch (err) {
      return { success: false };
    }
  };

  const removeFromCart = async (cartId) => {
    try {
      await axios.delete(`${API_BASE_URL}/cart/${cartId}`);
      fetchCart();
      return { success: true };
    } catch (err) {
      return { success: false };
    }
  };

  return (
    <CartContext.Provider value={{ cartItems, cartCount, totalPrice, isLoading, addToCart, updateQuantity, removeFromCart }}>
      {children}
    </CartContext.Provider>
  );
}

export const useCart = () => useContext(CartContext);
