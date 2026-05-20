import { useCart } from '../context/CartContext';
import Navbar from '../components/Navbar';

export default function Cart() {
  const { cartItems, totalPrice, updateQuantity, removeFromCart } = useCart();

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-3xl mx-auto p-8">
        <h1 className="text-3xl font-bold mb-8">Your Cart</h1>
        {cartItems.length === 0 ? (
          <div className="text-center py-20 bg-white rounded-xl shadow-sm">
            <p className="text-gray-500 mb-4">Your cart is empty</p>
            <button className="bg-blue-600 text-white px-6 py-2 rounded-lg">Start Shopping</button>
          </div>
        ) : (
          <div className="space-y-4">
            {cartItems.map(item => (
              <div key={item.id} className="bg-white p-4 rounded-xl shadow-sm flex items-center">
                <img src={item.product.image_url} alt={item.product.name} className="w-20 h-20 object-cover rounded" />
                <div className="ml-4 flex-grow">
                  <h3 className="font-bold">{item.product.name}</h3>
                  <p className="text-gray-500">${item.product.price}</p>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="flex items-center border rounded">
                    <button onClick={() => updateQuantity(item.id, item.quantity - 1)} className="px-2 py-1">-</button>
                    <span className="px-4 font-bold">{item.quantity}</span>
                    <button onClick={() => updateQuantity(item.id, item.quantity + 1)} className="px-2 py-1">+</button>
                  </div>
                  <button onClick={() => removeFromCart(item.id)} className="text-red-500">🗑️</button>
                </div>
              </div>
            ))}
            <div className="bg-white p-6 rounded-xl shadow-sm mt-8">
              <div className="flex justify-between text-xl font-bold">
                <span>Total</span>
                <span>${totalPrice.toFixed(2)}</span>
              </div>
              <button className="w-full bg-blue-600 text-white py-3 rounded-lg mt-6 font-bold">Checkout</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
