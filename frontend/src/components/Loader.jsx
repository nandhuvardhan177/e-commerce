import React from 'react';

export default function Loader({ full = true }) {
  return (
    <div className={`flex items-center justify-center ${full ? 'min-h-[50vh]' : 'py-10'}`}>
      <div className="w-12 h-12 border-4 border-gray-200 border-t-blue-600 rounded-full animate-spin"></div>
    </div>
  );
}
