'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiPlus, HiPencil, HiTrash, HiArrowUp, HiArrowDown, HiCurrencyDollar, HiScale } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Select from '@/components/ui/Select';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import Badge from '@/components/ui/Badge';
import Card from '@/components/ui/Card';
import ConfirmDialog from '@/components/ui/ConfirmDialog';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const CATEGORIAS_INGRESO = [
  { value: 'venta', label: 'Venta' },
  { value: 'otro_ingreso', label: 'Otro Ingreso' },
];
const CATEGORIAS_EGRESO = [
  { value: 'compra', label: 'Compra' },
  { value: 'salario', label: 'Salario' },
  { value: 'alquiler', label: 'Alquiler' },
  { value: 'servicios', label: 'Servicios' },
  { value: 'transporte', label: 'Transporte' },
  { value: 'otro_egreso', label: 'Otro Egreso' },
];

export default function ContabilidadPage() {
  const [movimientos, setMovimientos] = useState<any[]>([]);
  const [balance, setBalance] = useState<any>({ ingresos: 0, egresos: 0, balance: 0 });
  const [flujoCaja, setFlujoCaja] = useState<any[]>([]);
  const [porCategoria, setPorCategoria] = useState<any>({ ingresos_por_categoria: [], egresos_por_categoria: [] });
  const [resumenMensual, setResumenMensual] = useState<any[]>([]);

  const [isLoading, setIsLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showDelete, setShowDelete] = useState(false);
  const [selected, setSelected] = useState<any>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [fechaDesde, setFechaDesde] = useState('');
  const [fechaHasta, setFechaHasta] = useState('');
  const [filtroTipo, setFiltroTipo] = useState('');
  const [page, setPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);

  const [form, setForm] = useState({ tipo: 'ingreso', categoria: 'venta', monto: '', descripcion: '', fecha: new Date().toISOString().split('T')[0] });

  useEffect(() => { fetchAll(); }, [fechaDesde, fechaHasta, filtroTipo, page]);

  const fetchAll = async () => {
    setIsLoading(true);
    try {
      const params: any = { page };
      if (fechaDesde) params.fecha_desde = fechaDesde;
      if (fechaHasta) params.fecha_hasta = fechaHasta;
      if (filtroTipo) params.tipo = filtroTipo;

      const [m, b, fc, pc, rm] = await Promise.all([
        api.get('/movimientos/', { params }),
        api.get('/movimientos/balance/', { params }),
        api.get('/movimientos/flujo-caja/').catch(() => ({ data: [] })),
        api.get('/movimientos/por-categoria/', { params }).catch(() => ({ data: { ingresos_por_categoria: [], egresos_por_categoria: [] } })),
        api.get('/movimientos/resumen-mensual/').catch(() => ({ data: [] })),
      ]);

      setMovimientos(m.data.results || m.data);
      setTotalCount(m.data.count || (m.data.results || m.data).length);
      setBalance(b.data);
      setFlujoCaja(fc.data);
      setPorCategoria(pc.data);
      setResumenMensual(rm.data);
    } catch (error) { toast.error('Error al cargar datos'); }
    finally { setIsLoading(false); }
  };

  const openCreate = () => {
    setSelected(null);
    setForm({ tipo: 'ingreso', categoria: 'venta', monto: '', descripcion: '', fecha: new Date().toISOString().split('T')[0] });
    setShowModal(true);
  };

  const openEdit = (m: any) => {
    setSelected(m);
    setForm({ tipo: m.tipo, categoria: m.categoria, monto: String(m.monto), descripcion: m.descripcion, fecha: m.fecha });
    setShowModal(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    const payload = { ...form, monto: Number(form.monto) };
    try {
      if (selected) { await api.put(`/movimientos/${selected.id}/`, payload); toast.success('Actualizado'); }
      else { await api.post('/movimientos/', payload); toast.success('Registrado'); }
      setShowModal(false); fetchAll();
    } catch (error) { toast.error('Error al guardar'); }
    finally { setIsSaving(false); }
  };

  const handleDelete = async () => {
    if (!selected) return;
    try { await api.delete(`/movimientos/${selected.id}/`); toast.success('Eliminado'); setShowDelete(false); fetchAll(); }
    catch (error) { toast.error('Error al eliminar'); }
  };

  const columns = [
    { key: 'fecha', label: 'Fecha', render: (v: string) => new Date(v).toLocaleDateString('es-ES') },
    { key: 'tipo', label: 'Tipo', render: (v: string) => (
      <Badge variant={v === 'ingreso' ? 'success' : 'danger'}>
        {v === 'ingreso' ? 'Ingreso' : 'Egreso'}
      </Badge>
    )},
    { key: 'categoria', label: 'Categoria', render: (v: string) => <span className="capitalize">{v.replace('_', ' ')}</span> },
    { key: 'descripcion', label: 'Descripcion' },
    { key: 'monto', label: 'Monto', render: (v: number, r: any) => (
      <span className={`font-semibold ${r.tipo === 'ingreso' ? 'text-green-600' : 'text-red-600'}`}>
        {r.tipo === 'ingreso' ? '+' : '-'} S/ {parseFloat(String(v)).toFixed(2)}
      </span>
    )},
    { key: 'usuario_nombre', label: 'Usuario' },
    { key: 'actions', label: '', render: (_: any, r: any) => (
      <div className="flex gap-1">
        <button onClick={(e) => { e.stopPropagation(); openEdit(r); }} className="p-1.5 rounded hover:bg-gray-100"><HiPencil className="w-4 h-4 text-gray-500" /></button>
        <button onClick={(e) => { e.stopPropagation(); setSelected(r); setShowDelete(true); }} className="p-1.5 rounded hover:bg-red-50"><HiTrash className="w-4 h-4 text-red-500" /></button>
      </div>
    )},
  ];

  const COLORS = ['#EC4899', '#8B5CF6', '#3B82F6', '#10B981', '#F59E0B', '#EF4444'];

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Contabilidad</h1>
            <p className="text-sm text-gray-500 mt-1">Control financiero y flujo de caja</p>
          </div>
          <Button onClick={openCreate} icon={<HiPlus className="w-4 h-4" />}>Nuevo Movimiento</Button>
        </div>

        {/* KPIs financieros */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-xl border border-green-200 p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-green-700 font-medium">Ingresos</p>
                <p className="text-2xl font-bold text-green-800 mt-1">S/ {parseFloat(balance.ingresos || 0).toFixed(2)}</p>
              </div>
              <HiArrowUp className="w-8 h-8 text-green-600" />
            </div>
          </div>
          <div className="bg-gradient-to-br from-red-50 to-red-100 rounded-xl border border-red-200 p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-red-700 font-medium">Egresos</p>
                <p className="text-2xl font-bold text-red-800 mt-1">S/ {parseFloat(balance.egresos || 0).toFixed(2)}</p>
              </div>
              <HiArrowDown className="w-8 h-8 text-red-600" />
            </div>
          </div>
          <div className={`bg-gradient-to-br rounded-xl border p-5 ${balance.balance >= 0 ? 'from-blue-50 to-blue-100 border-blue-200' : 'from-orange-50 to-orange-100 border-orange-200'}`}>
            <div className="flex items-center justify-between">
              <div>
                <p className={`text-sm font-medium ${balance.balance >= 0 ? 'text-blue-700' : 'text-orange-700'}`}>Balance</p>
                <p className={`text-2xl font-bold mt-1 ${balance.balance >= 0 ? 'text-blue-800' : 'text-orange-800'}`}>
                  S/ {parseFloat(balance.balance || 0).toFixed(2)}
                </p>
              </div>
              <HiScale className={`w-8 h-8 ${balance.balance >= 0 ? 'text-blue-600' : 'text-orange-600'}`} />
            </div>
          </div>
        </div>

        {/* Filtros */}
        <Card title="Filtros">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <Input label="Desde" type="date" value={fechaDesde} onChange={(e) => setFechaDesde(e.target.value)} />
            <Input label="Hasta" type="date" value={fechaHasta} onChange={(e) => setFechaHasta(e.target.value)} />
            <Select label="Tipo" options={[{ value: '', label: 'Todos' }, { value: 'ingreso', label: 'Ingresos' }, { value: 'egreso', label: 'Egresos' }]} value={filtroTipo} onChange={(e) => setFiltroTipo(e.target.value)} />
            <div className="flex items-end">
              <Button variant="secondary" onClick={() => { setFechaDesde(''); setFechaHasta(''); setFiltroTipo(''); }} className="w-full">Limpiar</Button>
            </div>
          </div>
        </Card>

        {/* Graficos */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Resumen mensual */}
          <Card title="Ingresos vs Egresos por Mes">
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={resumenMensual}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="mes" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: any) => `S/ ${v.toFixed(2)}`} />
                <Legend />
                <Bar dataKey="ingresos" fill="#10B981" radius={[6, 6, 0, 0]} />
                <Bar dataKey="egresos" fill="#EF4444" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Card>

          {/* Flujo de caja */}
          <Card title="Flujo de Caja (Mes Actual)">
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={flujoCaja}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="fecha" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: any) => `S/ ${v.toFixed(2)}`} />
                <Legend />
                <Line type="monotone" dataKey="acumulado" stroke="#8B5CF6" strokeWidth={2} name="Acumulado" />
                <Line type="monotone" dataKey="neto" stroke="#EC4899" strokeWidth={2} name="Neto Diario" />
              </LineChart>
            </ResponsiveContainer>
          </Card>

          {/* Ingresos por categoria */}
          <Card title="Ingresos por Categoria">
            {porCategoria.ingresos_por_categoria.length === 0 ? (
              <p className="text-center text-gray-400 py-8 text-sm">Sin datos</p>
            ) : (
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie data={porCategoria.ingresos_por_categoria} dataKey="total" nameKey="categoria" cx="50%" cy="50%" outerRadius={80} label={(e: any) => e.categoria}>
                    {porCategoria.ingresos_por_categoria.map((_: any, i: number) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip formatter={(v: any) => `S/ ${v.toFixed(2)}`} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </Card>

          {/* Egresos por categoria */}
          <Card title="Egresos por Categoria">
            {porCategoria.egresos_por_categoria.length === 0 ? (
              <p className="text-center text-gray-400 py-8 text-sm">Sin datos</p>
            ) : (
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie data={porCategoria.egresos_por_categoria} dataKey="total" nameKey="categoria" cx="50%" cy="50%" outerRadius={80} label={(e: any) => e.categoria}>
                    {porCategoria.egresos_por_categoria.map((_: any, i: number) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip formatter={(v: any) => `S/ ${v.toFixed(2)}`} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </Card>
        </div>

        {/* Tabla movimientos */}
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <div className="px-6 py-4 border-b">
            <h3 className="font-semibold text-gray-900">Historial de Movimientos</h3>
          </div>
          <Table columns={columns} data={movimientos} isLoading={isLoading} emptyMessage="Sin movimientos" totalCount={totalCount} page={page} onPageChange={setPage} />
        </div>
      </div>

      {/* Modal */}
      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={selected ? 'Editar Movimiento' : 'Nuevo Movimiento'}>
        <form onSubmit={handleSave} className="space-y-4">
          <Select
            label="Tipo *"
            options={[{ value: 'ingreso', label: 'Ingreso' }, { value: 'egreso', label: 'Egreso' }]}
            value={form.tipo}
            onChange={(e) => setForm({ ...form, tipo: e.target.value, categoria: e.target.value === 'ingreso' ? 'venta' : 'compra' })}
          />
          <Select
            label="Categoria *"
            options={form.tipo === 'ingreso' ? CATEGORIAS_INGRESO : CATEGORIAS_EGRESO}
            value={form.categoria}
            onChange={(e) => setForm({ ...form, categoria: e.target.value })}
          />
          <Input label="Monto *" type="number" step="0.01" required value={form.monto} onChange={(e) => setForm({ ...form, monto: e.target.value })} />
          <Input label="Fecha *" type="date" required value={form.fecha} onChange={(e) => setForm({ ...form, fecha: e.target.value })} />
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Descripcion *</label>
            <textarea required value={form.descripcion} onChange={(e) => setForm({ ...form, descripcion: e.target.value })} rows={2} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-pink-500" />
          </div>
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">{selected ? 'Actualizar' : 'Registrar'}</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog isOpen={showDelete} onClose={() => setShowDelete(false)} onConfirm={handleDelete} title="Eliminar Movimiento" message="Seguro?" confirmText="Eliminar" />
    </Layout>
  );
}
