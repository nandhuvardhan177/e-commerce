import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold">Welcome to E-Shop</h1>
      <Link to="/products" className="text-blue-500 underline">Browse Products</Link>
    </div>
  );
}
