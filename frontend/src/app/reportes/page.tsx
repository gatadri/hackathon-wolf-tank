'use client';

import { useState } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiDocumentReport, HiDownload } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Card from '@/components/ui/Card';

export default function ReportesPage() {
  const [fechaDesde, setFechaDesde] = useState('');
  const [fechaHasta, setFechaHasta] = useState('');
  const [reporteActivo, setReporteActivo] = useState('');
  const [data, setData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);

  const reportes = [
    { key: 'ventas', label: 'Ventas por Fecha', endpoint: '/reportes/ventas/' },
    { key: 'productos', label: 'Productos Mas Vendidos', endpoint: '/reportes/productos-mas-vendidos/' },
    { key: 'clientes', label: 'Clientes Frecuentes', endpoint: '/reportes/clientes-frecuentes/' },
    { key: 'stock', label: 'Stock Bajo', endpoint: '/reportes/stock-bajo/' },
    { key: 'mermas', label: 'Mermas', endpoint: '/reportes/mermas/' },
    { key: 'ganancias', label: 'Ganancias', endpoint: '/reportes/ganancias/' },
  ];

  const fetchReporte = async (key: string, endpoint: string) => {
    setIsLoading(true);
    setReporteActivo(key);
    try {
      const params: any = {};
      if (fechaDesde) params.fecha_desde = fechaDesde;
      if (fechaHasta) params.fecha_hasta = fechaHasta;
      const response = await api.get(endpoint, { params });
      setData(response.data);
    } catch (error) {
      toast.error('Error al generar reporte');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Reportes</h1>
          <p className="text-sm text-gray-500 mt-1">Analisis y reportes avanzados</p>
        </div>

        {/* Filtros */}
        <Card title="Filtros">
          <div className="flex items-end gap-4">
            <Input label="Desde" type="date" value={fechaDesde} onChange={(e) => setFechaDesde(e.target.value)} />
            <Input label="Hasta" type="date" value={fechaHasta} onChange={(e) => setFechaHasta(e.target.value)} />
          </div>
        </Card>

        {/* Botones de reportes */}
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {reportes.map((r) => (
            <button
              key={r.key}
              onClick={() => fetchReporte(r.key, r.endpoint)}
              className={`flex items-center gap-3 p-4 rounded-xl border transition-colors text-left ${
                reporteActivo === r.key ? 'border-pink-300 bg-pink-50' : 'border-gray-200 bg-white hover:border-pink-200'
              }`}
            >
              <HiDocumentReport className={`w-5 h-5 ${reporteActivo === r.key ? 'text-pink-600' : 'text-gray-400'}`} />
              <span className="text-sm font-medium text-gray-700">{r.label}</span>
            </button>
          ))}
        </div>

        {/* Resultado */}
        {isLoading && (
          <div className="flex justify-center py-8">
            <svg className="animate-spin h-8 w-8 text-pink-600" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
          </div>
        )}

        {data && !isLoading && (
          <Card title="Resultado">
            <pre className="text-xs bg-gray-50 p-4 rounded-lg overflow-auto max-h-96">
              {JSON.stringify(data, null, 2)}
            </pre>
          </Card>
        )}
      </div>
    </Layout>
  );
}
