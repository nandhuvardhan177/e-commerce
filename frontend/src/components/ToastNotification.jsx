import React from 'react';

export default function ToastNotification({ message, type = 'success' }) {
  const bg = type === 'success' ? 'bg-green-500' : type === 'error' ? 'bg-red-500' : 'bg-blue-500';

  return (
    <div className={`fixed top-4 right-4 z-50 px-6 py-3 rounded-lg shadow-lg text-white ${bg} flex items-center gap-3 animate-slide-in`}>
      <div className="text-xl">
        {type === 'success' && '✓'}
        {type === 'error' && '✕'}
        {type === 'info' && 'ℹ️'}
      </div>
      <span className="font-medium">{message}</span>
    </div>
  );
}
