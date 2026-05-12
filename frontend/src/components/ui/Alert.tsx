'use client';

import { HiExclamation, HiCheckCircle, HiInformationCircle, HiXCircle } from 'react-icons/hi';

interface AlertProps {
  type: 'success' | 'error' | 'warning' | 'info';
  title?: string;
  message: string;
}

export default function Alert({ type, title, message }: AlertProps) {
  const config = {
    success: { bg: 'bg-green-50 border-green-200', text: 'text-green-800', icon: HiCheckCircle, iconColor: 'text-green-500' },
    error: { bg: 'bg-red-50 border-red-200', text: 'text-red-800', icon: HiXCircle, iconColor: 'text-red-500' },
    warning: { bg: 'bg-yellow-50 border-yellow-200', text: 'text-yellow-800', icon: HiExclamation, iconColor: 'text-yellow-500' },
    info: { bg: 'bg-blue-50 border-blue-200', text: 'text-blue-800', icon: HiInformationCircle, iconColor: 'text-blue-500' },
  };

  const { bg, text, icon: Icon, iconColor } = config[type];

  return (
    <div className={`flex items-start gap-3 p-4 rounded-lg border ${bg}`}>
      <Icon className={`w-5 h-5 mt-0.5 flex-shrink-0 ${iconColor}`} />
      <div>
        {title && <p className={`font-medium ${text}`}>{title}</p>}
        <p className={`text-sm ${text}`}>{message}</p>
      </div>
    </div>
  );
}
