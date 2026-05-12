'use client';

import { useEffect, useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { useAuthStore } from '@/store/authStore';
import Link from 'next/link';
import {
  HiOutlineChartBar,
  HiOutlineCash,
  HiOutlineUsers,
  HiOutlineCube,
  HiOutlineCalendar,
  HiOutlineTicket,
  HiOutlineTruck,
  HiOutlineDocumentReport,
  HiOutlineLogout,
  HiMenu,
  HiOutlineCurrencyDollar,
  HiOutlineTrash,
} from 'react-icons/hi';
import { GiFlowerPot } from 'react-icons/gi';

const menuItems = [
  { name: 'Dashboard', href: '/dashboard', icon: HiOutlineChartBar },
  { name: 'Ventas', href: '/ventas', icon: HiOutlineCash },
  { name: 'Clientes', href: '/clientes', icon: HiOutlineUsers },
  { name: 'Inventario', href: '/inventario', icon: HiOutlineCube },
  { name: 'Pedidos', href: '/pedidos', icon: HiOutlineCalendar },
  { name: 'Cupones', href: '/cupones', icon: HiOutlineTicket },
  { name: 'Mermas', href: '/mermas', icon: HiOutlineTrash },
  { name: 'Proveedores', href: '/proveedores', icon: HiOutlineTruck },
  { name: 'Contabilidad', href: '/contabilidad', icon: HiOutlineCurrencyDollar },
  { name: 'Reportes', href: '/reportes', icon: HiOutlineDocumentReport },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, isAuthenticated, isLoading, logout, checkAuth } = useAuthStore();
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    checkAuth();
  }, [checkAuth]);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, isLoading, router]);

  const handleLogout = async () => {
    await logout();
    router.push('/login');
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <svg className="animate-spin h-10 w-10 text-pink-600" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
      </div>
    );
  }

  if (!isAuthenticated) return null;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className={`fixed top-0 left-0 z-40 h-screen transition-transform ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'} bg-white border-r border-gray-200 w-64`}>
        <div className="h-full flex flex-col">
          {/* Logo */}
          <div className="flex items-center gap-2 px-6 py-5 border-b border-gray-200">
            <GiFlowerPot className="w-7 h-7 text-pink-600" />
            <span className="text-xl font-bold text-gray-900">Floreria ERP</span>
          </div>

          {/* Nav */}
          <nav className="flex-1 px-3 py-4 overflow-y-auto">
            <ul className="space-y-1">
              {menuItems.map((item) => {
                const isActive = pathname === item.href;
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                        isActive
                          ? 'bg-pink-50 text-pink-700'
                          : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                      }`}
                    >
                      <item.icon className={`w-5 h-5 ${isActive ? 'text-pink-600' : 'text-gray-400'}`} />
                      {item.name}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </nav>

          {/* User */}
          <div className="p-4 border-t border-gray-200">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-9 h-9 rounded-full bg-pink-100 flex items-center justify-center">
                <span className="text-sm font-semibold text-pink-700">
                  {user?.nombre?.charAt(0).toUpperCase()}
                </span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900 truncate">{user?.nombre}</p>
                <p className="text-xs text-gray-500 truncate">{user?.rol_nombre}</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 w-full px-3 py-2 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
            >
              <HiOutlineLogout className="w-4 h-4" />
              Cerrar sesion
            </button>
          </div>
        </div>
      </aside>

      {/* Main */}
      <div className={`${sidebarOpen ? 'ml-64' : 'ml-0'} transition-all duration-300`}>
        <header className="bg-white border-b border-gray-200 sticky top-0 z-30">
          <div className="flex items-center justify-between px-6 py-3">
            <button onClick={() => setSidebarOpen(!sidebarOpen)} className="p-2 rounded-lg hover:bg-gray-100">
              <HiMenu className="w-5 h-5 text-gray-600" />
            </button>
            <span className="text-sm text-gray-500">
              {new Date().toLocaleDateString('es-ES', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
            </span>
          </div>
        </header>
        <main className="p-6">{children}</main>
      </div>
    </div>
  );
}
