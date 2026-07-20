import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { io } from 'socket.io-client';
import { cartAPI } from '../services/api';

const CartContext = createContext(null);
const SOCKET_URL = 'http://localhost:4001';
const DEFAULT_USER_ID = 1;

export function CartProvider({ children }) {
  const [cartItems, setCartItems] = useState([]);
  const [cartCount, setCartCount] = useState(0);
  const [totalPrice, setTotalPrice] = useState(0);
  const [socket, setSocket] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    const newSocket = io(SOCKET_URL);
    newSocket.on('connect', () => {
      newSocket.emit('join_user_room', DEFAULT_USER_ID);
    });
    newSocket.on('cart_updated', () => {
      fetchCart();
    });
    setSocket(newSocket);
    return () => newSocket.disconnect();
  }, []);

  const fetchCart = useCallback(async () => {
    setIsLoading(true);
    try {
      const res = await cartAPI.getCart();
      if (res.data.success) {
        setCartItems(res.data.data.items);
        setCartCount(res.data.data.items.length);
        setTotalPrice(res.data.data.total);
      }
    } catch (err) {
      console.error('Failed to fetch cart:', err);
      showToast('Failed to load cart', 'error');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCart();
  }, [fetchCart]);

  const showToast = (msg, type = 'success') => {
    setToast({ message: msg, type });
    setTimeout(() => setToast(null), 3000);
  };

  const addToCart = async (product, quantity = 1, selectedSize = null) => {
    try {
      await cartAPI.addToCart({
        user_id: DEFAULT_USER_ID,
        product_id: product.id,
        quantity,
        selected_size: selectedSize
      });
      fetchCart();
      if (socket) {
        socket.emit('add_to_cart', {
          userId: DEFAULT_USER_ID,
          productName: product.name,
        });
      }
      showToast(`${product.name}${selectedSize ? ` (${selectedSize})` : ''} added to cart!`);
      return { success: true };
    } catch (err) {
      showToast('Failed to add item', 'error');
      return { success: false };
    }
  };

  const updateQuantity = async (cartItemId, quantity) => {
    if (quantity <= 0) {
      return removeFromCart(cartItemId);
    }
    try {
      await cartAPI.updateCartItem(cartItemId, { quantity });
      fetchCart();
      showToast('Cart updated');
      return { success: true };
    } catch (err) {
      showToast('Failed to update', 'error');
      return { success: false };
    }
  };

  const removeFromCart = async (cartItemId) => {
    try {
      await cartAPI.removeFromCart(cartItemId);
      fetchCart();
      showToast('Item removed from cart');
      return { success: true };
    } catch (err) {
      showToast('Failed to remove', 'error');
      return { success: false };
    }
  };

  const clearCart = async () => {
    try {
      for (const item of cartItems) {
        await cartAPI.removeFromCart(item.id);
      }
      fetchCart();
      showToast('Cart cleared');
      return { success: true };
    } catch (err) {
      showToast('Failed to clear cart', 'error');
      return { success: false };
    }
  };

  return (
    <CartContext.Provider
      value={{
        cartItems,
        cartCount,
        totalPrice,
        isLoading,
        toast,
        showToast,
        addToCart,
        updateQuantity,
        removeFromCart,
        clearCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
}

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
};

export const useToast = () => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useToast must be used within a CartProvider');
  }
  return { showToast: context.showToast, toast: context.toast };
};
