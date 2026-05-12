'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiPlus, HiTrash, HiExclamation } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Select from '@/components/ui/Select';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import Card from '@/components/ui/Card';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const MOTIVOS = [
  { value: 'marchito', label: 'Marchito' },
  { value: 'roto', label: 'Roto' },
  { value: 'sobrante', label: 'Sobrante' },
  { value: 'vencido', label: 'Vencido' },
  { value: 'otro', label: 'Otro' },
];

export default function MermasPage() {
  const [mermas, setMermas] = useState<any[]>([]);
  const [productos, setProductos] = useState<any[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [form, setForm] = useState({ producto: '', cantidad: '', motivo: 'marchito', descripcion: '', fecha: new Date().toISOString().split('T')[0] });

  useEffect(() => { fetchAll(); }, []);

  const fetchAll = async () => {
    try {
      const [m, p, s] = await Promise.all([
        api.get('/mermas/'),
        api.get('/productos/'),
        api.get('/mermas/estadisticas/'),
      ]);
      setMermas(m.data.results || m.data);
      setProductos(p.data.results || p.data);
      setStats(s.data);
    } catch (error) { toast.error('Error al cargar'); }
    finally { setIsLoading(false); }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      await api.post('/mermas/', { ...form, producto: Number(form.producto), cantidad: Number(form.cantidad) });
      toast.success('Merma registrada');
      setShowModal(false);
      setForm({ producto: '', cantidad: '', motivo: 'marchito', descripcion: '', fecha: new Date().toISOString().split('T')[0] });
      fetchAll();
    } catch (error: any) { toast.error(error.response?.data?.detail || 'Error'); }
    finally { setIsSaving(false); }
  };

  const columns = [
    { key: 'fecha', label: 'Fecha', render: (v: string) => new Date(v).toLocaleDateString('es-ES') },
    { key: 'producto_nombre', label: 'Producto' },
    { key: 'cantidad', label: 'Cantidad', render: (v: number) => parseFloat(String(v)).toFixed(0) },
    { key: 'motivo_display', label: 'Motivo' },
    { key: 'costo_estimado', label: 'Costo', render: (v: number) => <span className="text-red-600 font-semibold">S/ {parseFloat(String(v)).toFixed(2)}</span> },
    { key: 'usuario_nombre', label: 'Registrado por' },
  ];

  const productosMermas = stats?.productos_mas_mermas || [];

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Mermas</h1>
            <p className="text-sm text-gray-500 mt-1">Control de perdidas y desperdicios</p>
          </div>
          <Button onClick={() => setShowModal(true)} icon={<HiPlus className="w-4 h-4" />}>Registrar Merma</Button>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-red-100 flex items-center justify-center">
                <HiExclamation className="w-6 h-6 text-red-600" />
              </div>
              <div>
                <p className="text-sm text-gray-500">Total Mermas (mes)</p>
                <p className="text-xl font-bold">{stats?.total_mermas || 0}</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-orange-100 flex items-center justify-center">
                <HiTrash className="w-6 h-6 text-orange-600" />
              </div>
              <div>
                <p className="text-sm text-gray-500">Costo Total (mes)</p>
                <p className="text-xl font-bold">S/ {parseFloat(stats?.costo_total || 0).toFixed(2)}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Grafico */}
        {productosMermas.length > 0 && (
          <Card title="Productos con Mas Mermas">
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={productosMermas.map((p: any) => ({ nombre: p.producto__nombre, total: parseFloat(p.total) }))}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="nombre" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="total" fill="#EF4444" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        )}

        {/* Tabla */}
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <Table columns={columns} data={mermas} isLoading={isLoading} emptyMessage="Sin mermas registradas" />
        </div>
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Registrar Merma">
        <form onSubmit={handleSave} className="space-y-4">
          <Select label="Producto *" required options={productos.map((p: any) => ({ value: p.id, label: `${p.nombre} (Stock: ${parseFloat(p.stock_actual).toFixed(0)})` }))} value={form.producto} onChange={(e) => setForm({ ...form, producto: e.target.value })} placeholder="Seleccionar..." />
          <Input label="Cantidad *" type="number" step="0.01" required value={form.cantidad} onChange={(e) => setForm({ ...form, cantidad: e.target.value })} />
          <Select label="Motivo *" required options={MOTIVOS} value={form.motivo} onChange={(e) => setForm({ ...form, motivo: e.target.value })} />
          <Input label="Fecha *" type="date" required value={form.fecha} onChange={(e) => setForm({ ...form, fecha: e.target.value })} />
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Descripcion</label>
            <textarea value={form.descripcion} onChange={(e) => setForm({ ...form, descripcion: e.target.value })} rows={2} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm" />
          </div>
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">Registrar</Button>
          </div>
        </form>
      </Modal>
    </Layout>
  );
}
