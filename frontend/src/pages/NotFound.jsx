import { Link } from 'react-router-dom';

export default function NotFound() {
  return (
    <div className="min-h-[60vh] bg-gray-50 flex items-center justify-center">
      <div className="text-center">
        <div className="text-9xl font-extrabold text-gray-200 mb-4">404</div>
        <h1 className="text-3xl font-bold text-gray-900 mb-3">Page Not Found</h1>
        <p className="text-gray-600 mb-8 max-w-md mx-auto">
          The page you are looking for doesn't exist or has been moved.
        </p>
        <Link
          to="/"
          className="inline-flex items-center gap-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white px-8 py-3 rounded-full font-bold shadow-lg hover:shadow-xl hover:from-blue-700 hover:to-indigo-700 transition-all"
        >
          Back to Home
          <span>→</span>
        </Link>
      </div>
    </div>
  );
}
