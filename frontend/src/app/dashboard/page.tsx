'use client';

import { useEffect, useState } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiCash, HiTrendingUp, HiClock, HiExclamation, HiUsers, HiCurrencyDollar } from 'react-icons/hi';
import Card from '@/components/ui/Card';
import Alert from '@/components/ui/Alert';
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts';

const COLORS = ['#EC4899', '#8B5CF6', '#3B82F6', '#10B981', '#F59E0B', '#EF4444'];

export default function DashboardPage() {
  const [data, setData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => { fetchDashboard(); }, []);

  const fetchDashboard = async () => {
    try {
      const response = await api.get('/dashboard/principal/');
      setData(response.data);
    } catch (error) {
      toast.error('Error al cargar dashboard');
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading || !data) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <svg className="animate-spin h-8 w-8 text-pink-600" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
        </div>
      </Layout>
    );
  }

  const kpis = [
    { label: 'Ventas del Dia', value: `S/ ${data.kpis.ventas_dia.toFixed(2)}`, icon: HiCash, color: 'bg-blue-500' },
    { label: 'Ventas del Mes', value: `S/ ${data.kpis.ventas_mes.toFixed(2)}`, icon: HiTrendingUp, color: 'bg-green-500' },
    { label: 'Ganancias Mes', value: `S/ ${data.kpis.ganancias_mes.toFixed(2)}`, icon: HiCurrencyDollar, color: 'bg-purple-500' },
    { label: 'Pedidos Pendientes', value: data.kpis.pedidos_pendientes, icon: HiClock, color: 'bg-orange-500' },
    { label: 'Stock Bajo', value: data.kpis.productos_stock_bajo, icon: HiExclamation, color: 'bg-red-500' },
    { label: 'Clientes Nuevos', value: data.kpis.clientes_nuevos, icon: HiUsers, color: 'bg-pink-500' },
  ];

  const ventasPorMes = data.graficos.ventas_por_mes || [];
  const productosTop = (data.graficos.productos_mas_vendidos || []).map((p: any) => ({ nombre: p.producto__nombre, cantidad: p.cantidad }));
  const categoriasTop = (data.graficos.categorias_mas_vendidas || []).map((c: any) => ({ nombre: c.producto__categoria__nombre, value: parseFloat(c.total) }));
  const iVsE = [
    { name: 'Ingresos', value: data.graficos.ingresos_vs_egresos.ingresos },
    { name: 'Egresos', value: data.graficos.ingresos_vs_egresos.egresos },
  ];

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-sm text-gray-500 mt-1">Resumen de metricas del negocio</p>
        </div>

        {/* KPIs */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {kpis.map((kpi) => (
            <div key={kpi.label} className="bg-white rounded-xl border border-gray-200 p-5 flex items-center gap-4">
              <div className={`w-12 h-12 rounded-lg ${kpi.color} flex items-center justify-center`}>
                <kpi.icon className="w-6 h-6 text-white" />
              </div>
              <div>
                <p className="text-sm text-gray-500">{kpi.label}</p>
                <p className="text-xl font-bold text-gray-900">{kpi.value}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Alertas */}
        {(data.alertas.stock_bajo > 0 || data.alertas.pedidos_proximos > 0) && (
          <Alert
            type="warning"
            title="Alertas del sistema"
            message={[
              data.alertas.stock_bajo > 0 ? `${data.alertas.stock_bajo} productos con stock bajo` : '',
              data.alertas.pedidos_proximos > 0 ? `${data.alertas.pedidos_proximos} pedidos proximos` : '',
            ].filter(Boolean).join(' | ')}
          />
        )}

        {/* Graficos */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Ventas por mes */}
          <Card title="Ventas por Mes">
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={ventasPorMes}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="mes" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v: any) => `S/ ${v.toFixed(2)}`} />
                <Bar dataKey="total" fill="#EC4899" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Card>

          {/* Ingresos vs Egresos */}
          <Card title="Ingresos vs Egresos (Mes)">
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={iVsE} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                  <Cell fill="#10B981" />
                  <Cell fill="#EF4444" />
                </Pie>
                <Tooltip formatter={(v: any) => `S/ ${v.toFixed(2)}`} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </Card>

          {/* Productos mas vendidos */}
          <Card title="Productos Mas Vendidos">
            {productosTop.length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-8">Sin datos</p>
            ) : (
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={productosTop} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis type="number" tick={{ fontSize: 12 }} />
                  <YAxis dataKey="nombre" type="category" tick={{ fontSize: 11 }} width={120} />
                  <Tooltip />
                  <Bar dataKey="cantidad" fill="#8B5CF6" radius={[0, 8, 8, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </Card>

          {/* Categorias */}
          <Card title="Categorias Mas Vendidas">
            {categoriasTop.length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-8">Sin datos</p>
            ) : (
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie data={categoriasTop} dataKey="value" nameKey="nombre" cx="50%" cy="50%" outerRadius={80} label={(e: any) => e.nombre}>
                    {categoriasTop.map((_: any, i: number) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip formatter={(v: any) => `S/ ${v.toFixed(2)}`} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </Card>
        </div>
      </div>
    </Layout>
  );
}
